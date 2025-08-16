import asyncio
import json
import time
import requests
import subprocess
import threading
from datetime import datetime
from typing import Dict, List, Any
import yaml
import os
from flask import Flask, jsonify, render_template_string, request, Response
from flask_cors import CORS
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Template HTML untuk dashboard Flask
# Penambahan kecil: Memberi tahu pengguna tentang sifat serverless di dashboard
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FMAA BDI Agent Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f4f4f4; color: #333; }
        .container { background-color: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1, h2 { color: #0056b3; }
        pre { background-color: #eee; padding: 10px; border-radius: 4px; overflow-x: auto; }
        .status-ok { color: green; font-weight: bold; }
        .status-error { color: red; font-weight: bold; }
        .refresh-btn { background-color: #0056b3; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin: 10px 0; }
        .refresh-btn:hover { background-color: #004494; }
        .note { font-style: italic; color: #666; font-size: 0.9em; }
    </style>
    <script>
        function refreshData() {
            document.getElementById('refresh-btn').innerText = 'Refreshing...';
            fetch('/api/refresh', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert('Failed to refresh data: ' + data.error);
                        document.getElementById('refresh-btn').innerText = 'Refresh Data';
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Error refreshing data');
                    document.getElementById('refresh-btn').innerText = 'Refresh Data';
                });
        }
        
        // Auto-refresh every 30 seconds
        setInterval(() => {
            location.reload();
        }, 30000);
    </script>
</head>
<body>
    <div class="container">
        <h1>FMAA BDI Agent Dashboard</h1>
        <button id="refresh-btn" class="refresh-btn" onclick="refreshData()">Refresh Data</button>
        <p>Last Updated: {{ beliefs.last_updated or 'Never' }}</p>
        <h2>Beliefs (Current System State)</h2>
        <pre>{{ beliefs | tojson(indent=2) }}</pre>
        <h2>Desires (Goals)</h2>
        <pre>{{ desires | tojson(indent=2) }}</pre>
        <h2>Intentions (Actions)</h2>
        <pre>{{ intentions | tojson(indent=2) }}</pre>
        <h2>System Status</h2>
        <p>Agent Running: <span class="{{ 'status-ok' if running else 'status-error' }}">{{ 'True' if running else 'False' }}</span></p>
        <p class="note"><b>Note:</b> In a serverless environment (like Vercel), the agent runs a single BDI cycle on load and on each refresh. The 'Running: False' status is expected as there is no continuous background process.</p>
    </div>
</body>
</html>
"""

class BeliefSystem:
    def __init__(self, config: Dict):
        self.config = config
        self.beliefs = {
            'system_health': 100, 
            'resource_usage': 0, 
            'active_agents': [], 
            'revenue_metrics': {}, 
            'cloud_status': {}, 
            'last_updated': None
        }

    async def update_beliefs(self):
        try:
            logger.info("Updating beliefs...")
            self.beliefs['resource_usage'] = self._get_resource_usage()
            self.beliefs['cloud_status'] = await self._check_cloud_services()
            self.beliefs['revenue_metrics'] = await self._fetch_revenue_metrics()
            self.beliefs['last_updated'] = datetime.now().isoformat()
            logger.info(f"🧠 Beliefs Updated: {self.beliefs['system_health']}% System Health")
        except Exception as e: 
            logger.error(f"❌ Belief Update Error: {e}")

    def _get_resource_usage(self) -> float:
        try:
            # psutil might not work in Vercel due to restricted permissions
            import psutil
            return psutil.cpu_percent(interval=1)
        except Exception as e:
            logger.warning(f"⚠️  Could not get CPU usage ({e}), using fallback.")
            return 5.0

    async def _check_cloud_services(self) -> Dict:
        services = {
            'github_actions': await self._ping_github(),
            'vercel_api': await self._ping_vercel(),
            'supabase_db': await self._ping_supabase(),
            'huggingface': await self._ping_huggingface()
        }
        return services

    async def _ping_github(self) -> bool:
        try:
            r = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get('https://api.github.com/zen', timeout=5)
            )
            return r.status_code == 200
        except: 
            return False

    async def _ping_vercel(self) -> bool:
        try:
            # This endpoint needs authentication, so we check for success or auth error
            headers = {'Authorization': f'Bearer {self.config.get("secrets", {}).get("VERCEL_TOKEN", "")}'}
            r = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get('https://api.vercel.com/v2/user', headers=headers, timeout=5)
            )
            return r.status_code in [200, 401, 403]
        except: 
            return False

    async def _ping_supabase(self) -> bool:
        try:
            if not self.config.get('cloud_services', {}).get('supabase', {}).get('url'):
                return False
            url = self.config['cloud_services']['supabase']['url']
            key = self.config.get('secrets', {}).get('SUPABASE_KEY', '')
            r = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get(
                    f"{url}/rest/v1/", 
                    headers={'apikey': key}, 
                    timeout=5
                )
            )
            return r.status_code in [200, 401, 404]
        except: 
            return False

    async def _ping_huggingface(self) -> bool:
        try:
            r = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get('https://huggingface.co/api/whoami', timeout=5)
            )
            return r.status_code in [200, 401]
        except: 
            return False

    async def _fetch_revenue_metrics(self) -> Dict:
        try:
            logger.info("📊 Fetching revenue metrics...")
            
            # Check if Supabase is configured with URL and Key
            supabase_url = self.config.get('cloud_services', {}).get('supabase', {}).get('url')
            supabase_key = self.config.get('secrets', {}).get('SUPABASE_KEY')

            if not supabase_url or not supabase_key:
                logger.info("Supabase URL or Key not configured, using real-time simulator.")
                from data_simulator import revenue_simulator
                return revenue_simulator.generate_real_time_metrics()
                
            try:
                from supabase import create_client, Client
            except ImportError:
                logger.info("Supabase client not available, using real-time simulator.")
                from data_simulator import revenue_simulator
                return revenue_simulator.generate_real_time_metrics()
            
            supabase: Client = create_client(supabase_url, supabase_key)
            response = supabase.table('revenue_metrics').select("*").limit(1).single().execute()
            
            if response.data:
                data = response.data
                data.pop('id', None)
                data.pop('name', None) 
                data.pop('updated_at', None)
                logger.info("✅ Real revenue data fetched from Supabase.")
                return data
            else: 
                raise Exception("No data found in Supabase table 'revenue_metrics'")
                
        except Exception as e:
            logger.warning(f"❌ Failed to fetch from Supabase: {e}. Using real-time simulator.")
            from data_simulator import revenue_simulator
            return revenue_simulator.generate_real_time_metrics()

class DesireEngine:
    def __init__(self, belief_system: BeliefSystem):
        self.belief_system = belief_system
        self.current_desires = []
        
    async def generate_desires(self):
        beliefs = self.belief_system.beliefs
        new_desires = []
        
        revenue = beliefs.get('revenue_metrics', {}).get('current_month', 0)
        target = beliefs.get('revenue_metrics', {}).get('target', 50000)
        
        if revenue < target * 0.8:
            new_desires.append({
                'type': 'revenue_optimization',
                'priority': 10,
                'target_increase': target - revenue,
                'strategy': 'aggressive_scaling'
            })
            
        if len(beliefs.get('active_agents', [])) < 5:
            new_desires.append({
                'type': 'agent_scaling',
                'priority': 6,
                'target_agents': 10,
                'deployment_strategy': 'gradual'
            })
            
        if beliefs.get('system_health', 100) < 90:
            new_desires.append({
                'type': 'system_optimization',
                'priority': 8,
                'target_health': 95,
                'strategy': 'performance_tuning'
            })
            
        self.current_desires = new_desires
        logger.info(f"🎯 Generated {len(new_desires)} desires")

class IntentionSystem:
    def __init__(self, belief_system: BeliefSystem, desire_engine: DesireEngine, config: Dict):
        self.belief_system = belief_system
        self.desire_engine = desire_engine
        self.config = config
        self.active_intentions = []
        
    async def form_intentions(self):
        desires = self.desire_engine.current_desires
        intentions = []
        
        for desire in desires:
            if desire['type'] == 'revenue_optimization':
                intentions.append({
                    'action': 'trigger_github_workflow',
                    'workflow': 'bdi-action.yml',
                    'parameters': {
                        'target_increase': str(desire.get('target_increase', 0)),
                        'strategy': desire.get('strategy', 'default')
                    },
                    'priority': desire.get('priority', 5)
                })
            elif desire['type'] == 'agent_scaling':
                intentions.append({
                    'action': 'deploy_agents',
                    'platform': 'vercel',
                    'count': desire.get('target_agents', 0),
                    'priority': desire.get('priority', 5)
                })
            elif desire['type'] == 'system_optimization':
                intentions.append({
                    'action': 'optimize_system',
                    'target_health': desire.get('target_health', 95),
                    'strategy': desire.get('strategy', 'default'),
                    'priority': desire.get('priority', 5)
                })
                
        intentions.sort(key=lambda x: x['priority'], reverse=True)
        self.active_intentions = intentions
        logger.info(f"⚡ Formed {len(intentions)} intentions")
        
    async def execute_intentions(self):
        for intention in self.active_intentions[:3]:
            try:
                await self._execute_single_intention(intention)
            except Exception as e:
                logger.error(f"❌ Execution failed for intention {intention.get('action')}: {e}")
                
    async def _execute_single_intention(self, intention: Dict):
        action = intention.get('action')
        logger.info(f"Executing intention: {action}")
        if action == 'trigger_github_workflow':
            await self._trigger_github_workflow(intention.get('workflow'), intention.get('parameters'))
        elif action == 'deploy_agents':
            await self._deploy_agents(intention)
        elif action == 'optimize_system':
            await self._optimize_system(intention)
            
    async def _trigger_github_workflow(self, workflow: str, params: Dict):
        logger.info(f"🔄 Triggering workflow: {workflow}")
        
        cfg = self.config
        owner = cfg.get('cloud_services', {}).get('github', {}).get('owner')
        repo = cfg.get('cloud_services', {}).get('github', {}).get('repo')
        token = cfg.get('secrets', {}).get('GITHUB_TOKEN')

        if not all([owner, repo, token]):
            logger.warning("GitHub owner, repo, or token not configured. Skipping workflow trigger.")
            return

        url = f'https://api.github.com/repos/{owner}/{repo}/actions/workflows/{workflow}/dispatches'
        headers = {'Authorization': f'token {token}', 'Accept': 'application/vnd.github.v3+json'}
        payload = {'ref': 'main', 'inputs': params}
        
        try:
            loop = asyncio.get_event_loop()
            r = await loop.run_in_executor(
                None, lambda: requests.post(url, headers=headers, json=payload, timeout=10)
            )
            if r.status_code == 204:
                logger.info("✅ Workflow triggered successfully.")
            else:
                logger.error(f"❌ Failed to trigger workflow: {r.status_code} - {r.text}")
        except Exception as e:
            logger.error(f"❌ API Call Error to GitHub: {e}")
            
    async def _deploy_agents(self, intention: Dict):
        logger.info(f"🚀 Deploying {intention.get('count')} agents to {intention.get('platform')}...")
        
        cfg = self.config
        token = cfg.get('secrets', {}).get('VERCEL_TOKEN')
        project_id = cfg.get('secrets', {}).get('VERCEL_PROJECT_ID')
        
        if not all([token, project_id]):
            logger.warning("Vercel token or project ID not configured. Skipping deployment.")
            return
            
        # This is a simplified placeholder. Real-world agent deployment is more complex.
        logger.info("✅ (Simulation) Vercel deployment triggered successfully!")
            
    async def _optimize_system(self, intention: Dict):
        logger.info(f"🔧 (Simulation) Optimizing system to reach {intention.get('target_health')}% health...")
        pass

class FMAABDIMaster:
    def __init__(self):
        self.config = self._load_config()
        self.belief_system = BeliefSystem(self.config)
        self.desire_engine = DesireEngine(self.belief_system)
        self.intention_system = IntentionSystem(self.belief_system, self.desire_engine, self.config)
        self.running = False
        self.app = Flask(__name__)
        CORS(self.app)
        self._setup_dashboard_routes()

    def _load_config(self) -> Dict:
        logger.info("✅ Loading configuration from environment variables.")
        return {
            'cloud_services': {
                'github': {'owner': os.getenv('GITHUB_OWNER'), 'repo': os.getenv('GITHUB_REPO')},
                'supabase': {'url': os.getenv('SUPABASE_URL')}
            },
            'secrets': {
                'GITHUB_TOKEN': os.getenv('GITHUB_TOKEN'),
                'SUPABASE_KEY': os.getenv('SUPABASE_KEY'),
                'VERCEL_TOKEN': os.getenv('VERCEL_TOKEN'),
                'VERCEL_PROJECT_ID': os.getenv('VERCEL_PROJECT_ID')
            },
            'revenue_targets': {'monthly_goal': int(os.getenv('MONTHLY_GOAL', '50000'))}
        }

    async def run_agent(self):
        # This method is for continuous local execution (e.g., via Termux)
        self.running = True
        logger.info("🚀 FMAA BDI Master Agent Starting in continuous mode...")
        cycle_count = 0
        while self.running:
            try:
                cycle_count += 1
                logger.info(f"\n🔄 BDI Cycle #{cycle_count}")
                await self.bdi_cycle()
                await asyncio.sleep(30)
            except KeyboardInterrupt:
                self.running = False
                logger.info("\n👋 Shutting down BDI Agent...")
            except Exception as e:
                logger.error(f"❌ Unhandled Error in BDI cycle: {e}")
                await asyncio.sleep(10)

    def _setup_dashboard_routes(self):
        @self.app.route('/')
        def dashboard():
            # In Vercel, the BDI cycle runs once before this route is available.
            return render_template_string(
                DASHBOARD_TEMPLATE,
                beliefs=self.belief_system.beliefs,
                desires=self.desire_engine.current_desires,
                intentions=self.intention_system.active_intentions,
                running=self.running
            )
        
        # FIX: Add a route for favicon.ico to prevent 404 errors
        @self.app.route('/favicon.ico')
        def favicon():
            return Response(status=204) # Return "No Content"
            
        @self.app.route('/api/status')
        def api_status():
            return jsonify({
                'status': 'running' if self.running else 'stopped',
                'serverless_mode': not self.running,
                'beliefs': self.belief_system.beliefs,
                'desires': len(self.desire_engine.current_desires),
                'intentions': len(self.intention_system.active_intentions)
            })
            
        @self.app.route('/api/refresh', methods=['POST'])
        def api_refresh():
            try:
                # Run a single BDI cycle on demand
                logger.info("Manual refresh triggered.")
                asyncio.run(self.bdi_cycle())
                return jsonify({'success': True})
            except Exception as e:
                logger.error(f"Error during manual refresh: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500

    def start_dashboard(self):
        # Used for local execution
        logger.info("🌐 Starting dashboard at http://0.0.0.0:8080")
        self.app.run(host='0.0.0.0', port=8080, debug=False)

    async def bdi_cycle(self):
        logger.info("🔄 Starting BDI Cycle...")
        await self.belief_system.update_beliefs()
        await self.desire_engine.generate_desires()
        await self.intention_system.form_intentions()
        await self.intention_system.execute_intentions()
        logger.info("✅ BDI Cycle Complete")

# --- Main Execution Logic ---
master_agent = FMAABDIMaster()
app = master_agent.app

# For Vercel, we need to run a single BDI cycle on startup to populate the dashboard.
# This code runs when Vercel loads the application.
if os.getenv('VERCEL'):
    logger.info("🚀 Vercel environment detected. Running initial BDI cycle...")
    try:
        asyncio.run(master_agent.bdi_cycle())
    except Exception as e:
        logger.error(f"Error during Vercel startup BDI cycle: {e}")

# This part is for local execution (like Termux)
if __name__ == '__main__':
    logger.info("🚀 Starting agent in local mode...")
    # The dashboard runs in a separate thread
    dashboard_thread = threading.Thread(target=master_agent.start_dashboard, daemon=True)
    dashboard_thread.start()
    # The agent's BDI loop runs in the main thread
    try:
        asyncio.run(master_agent.run_agent())
    except KeyboardInterrupt:
        logger.info("\n👋 Agent stopped by user.")
