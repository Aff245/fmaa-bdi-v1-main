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
from flask import Flask, jsonify, render_template_string, request
from flask_cors import CORS
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Template HTML untuk dashboard Flask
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
    </style>
    <script>
        function refreshData() {
            fetch('/api/refresh', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        location.reload();
                    } else {
                        alert('Failed to refresh data: ' + data.error);
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Error refreshing data');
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
        <button class="refresh-btn" onclick="refreshData()">Refresh Data</button>
        <p>Last Updated: {{ beliefs.last_updated or 'Never' }}</p>
        <h2>Beliefs (Current System State)</h2>
        <pre>{{ beliefs | tojson(indent=2) }}</pre>
        <h2>Desires (Goals)</h2>
        <pre>{{ desires | tojson(indent=2) }}</pre>
        <h2>Intentions (Actions)</h2>
        <pre>{{ intentions | tojson(indent=2) }}</pre>
        <h2>System Status</h2>
        <p>Running: <span class="{{ 'status-ok' if running else 'status-error' }}">{{ 'True' if running else 'False' }}</span></p>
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
            r = await asyncio.get_event_loop().run_in_executor(
                None, lambda: requests.get('https://api.vercel.com/v2/user', timeout=5)
            )
            return r.status_code in [200, 401]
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
            logger.info("📊 Fetching revenue metrics from Supabase...")
            
            # Check if Supabase is configured
            if not self.config.get('cloud_services', {}).get('supabase', {}).get('url'):
                logger.info("Supabase not configured, using real-time simulator")
                # Import and use the data simulator
                from data_simulator import revenue_simulator
                return revenue_simulator.generate_real_time_metrics()
                
            # Try to import supabase
            try:
                from supabase import create_client, Client
            except ImportError:
                logger.info("Supabase client not available, using real-time simulator")
                from data_simulator import revenue_simulator
                return revenue_simulator.generate_real_time_metrics()
            
            cfg = self.config
            url = cfg['cloud_services']['supabase']['url']
            key = cfg['secrets']['SUPABASE_KEY']
            
            if not key:
                logger.info("Supabase key not available, using real-time simulator")
                from data_simulator import revenue_simulator
                return revenue_simulator.generate_real_time_metrics()
            
            supabase: Client = create_client(url, key)
            response = supabase.table('revenue_metrics').select("*").limit(1).single().execute()
            data = response.data
            
            if data:
                # Clean up the data
                data.pop('id', None)
                data.pop('name', None) 
                data.pop('updated_at', None)
                logger.info("✅ Real revenue data fetched from Supabase.")
                return data
            else: 
                raise Exception("No data found in Supabase")
                
        except Exception as e:
            logger.warning(f"❌ Failed to fetch from Supabase: {e}. Using real-time simulator.")
            # Fallback to real-time simulator
            from data_simulator import revenue_simulator
            return revenue_simulator.generate_real_time_metrics()

class DesireEngine:
    def __init__(self, belief_system: BeliefSystem):
        self.belief_system = belief_system
        self.current_desires = []
        
    async def generate_desires(self):
        beliefs = self.belief_system.beliefs
        new_desires = []
        
        revenue = beliefs['revenue_metrics'].get('current_month', 0)
        target = beliefs['revenue_metrics'].get('target', 50000)
        
        if revenue < target * 0.8:
            new_desires.append({
                'type': 'revenue_optimization',
                'priority': 10,
                'target_increase': target - revenue,
                'strategy': 'aggressive_scaling'
            })
            
        if len(beliefs['active_agents']) < 5:
            new_desires.append({
                'type': 'agent_scaling',
                'priority': 6,
                'target_agents': 10,
                'deployment_strategy': 'gradual'
            })
            
        # Add system health desire
        if beliefs['system_health'] < 90:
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
                        'target_increase': str(desire['target_increase']),
                        'strategy': desire['strategy']
                    },
                    'priority': desire['priority']
                })
            elif desire['type'] == 'agent_scaling':
                intentions.append({
                    'action': 'deploy_agents',
                    'platform': 'vercel',
                    'count': desire['target_agents'],
                    'priority': desire['priority']
                })
            elif desire['type'] == 'system_optimization':
                intentions.append({
                    'action': 'optimize_system',
                    'target_health': desire['target_health'],
                    'strategy': desire['strategy'],
                    'priority': desire['priority']
                })
                
        intentions.sort(key=lambda x: x['priority'], reverse=True)
        self.active_intentions = intentions
        logger.info(f"⚡ Formed {len(intentions)} intentions")
        
    async def execute_intentions(self):
        for intention in self.active_intentions[:3]:  # Execute top 3 intentions
            try:
                await self._execute_single_intention(intention)
                logger.info(f"✅ Executed: {intention['action']}")
            except Exception as e:
                logger.error(f"❌ Execution failed: {intention['action']} - {e}")
                
    async def _execute_single_intention(self, intention: Dict):
        if intention['action'] == 'trigger_github_workflow':
            await self._trigger_github_workflow(intention['workflow'], intention['parameters'])
        elif intention['action'] == 'deploy_agents':
            await self._deploy_agents(intention)
        elif intention['action'] == 'optimize_system':
            await self._optimize_system(intention)
            
    async def _trigger_github_workflow(self, workflow: str, params: Dict):
        logger.info(f"🔄 Triggering workflow: {workflow}")
        
        # Check if GitHub is configured
        if not self.config.get('cloud_services', {}).get('github', {}).get('owner'):
            logger.warning("GitHub not configured, skipping workflow trigger")
            return
            
        cfg = self.config
        owner = cfg['cloud_services']['github']['owner']
        repo = cfg['cloud_services']['github']['repo']
        token = cfg['secrets']['GITHUB_TOKEN']
        
        url = f'https://api.github.com/repos/{owner}/{repo}/actions/workflows/{workflow}/dispatches'
        headers = {
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        payload = {
            'ref': 'main',
            'inputs': params
        }
        
        try:
            loop = asyncio.get_event_loop()
            r = await loop.run_in_executor(
                None, 
                lambda: requests.post(url, headers=headers, json=payload, timeout=10)
            )
            if r.status_code == 204:
                logger.info("✅ Workflow triggered successfully")
            else:
                logger.error(f"❌ Failed to trigger workflow: {r.status_code} - {r.text}")
        except Exception as e:
            logger.error(f"❌ API Call Error: {e}")
            
    async def _deploy_agents(self, intention: Dict):
        logger.info(f"🚀 Deploying {intention['count']} agents to {intention['platform']}...")
        
        # Check if Vercel is configured
        if not self.config.get('secrets', {}).get('VERCEL_TOKEN'):
            logger.warning("Vercel not configured, skipping deployment")
            return
            
        cfg = self.config
        token = cfg['secrets']['VERCEL_TOKEN']
        project_id = cfg['secrets']['VERCEL_PROJECT_ID']
        owner = cfg['cloud_services']['github']['owner']
        repo = cfg['cloud_services']['github']['repo']
        
        url = f"https://api.vercel.com/v13/deployments"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        payload = {
            "name": f"fmaa-bdi-agent-v1",
            "projectId": project_id,
            "target": "production",
            "gitSource": {
                "type": "github",
                "repoId": 1037687440,
                "repo": repo,
                "owner": owner,
                "ref": "main"
            }
        }
        
        try:
            loop = asyncio.get_event_loop()
            r = await loop.run_in_executor(
                None, 
                lambda: requests.post(url, headers=headers, json=payload, timeout=20)
            )
            if r.status_code in [200, 201, 202]:
                logger.info(f"✅ Vercel deployment triggered successfully! ID: {r.json().get('id')}")
            else:
                logger.error(f"❌ Vercel deployment failed: {r.status_code} - {r.text}")
        except Exception as e:
            logger.error(f"❌ Vercel API Call Error: {e}")
            
    async def _optimize_system(self, intention: Dict):
        logger.info(f"🔧 Optimizing system to reach {intention['target_health']}% health...")
        # Placeholder for system optimization logic
        # This could include memory cleanup, cache clearing, etc.
        pass

class FMAABDIMaster:
    def __init__(self):
        self.config = self._load_config()
        self.belief_system = BeliefSystem(self.config)
        self.desire_engine = DesireEngine(self.belief_system)
        self.intention_system = IntentionSystem(self.belief_system, self.desire_engine, self.config)
        self.running = False
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for all routes
        self._setup_dashboard_routes()

    def _load_config(self) -> Dict:
        # Always use environment variables for Vercel deployment
        logger.info("✅ Loading configuration from environment variables.")
        return {
            'cloud_services': {
                'github': {
                    'owner': os.getenv('GITHUB_OWNER', 'Aff245'),
                    'repo': os.getenv('GITHUB_REPO', 'fmaa-bdi-v1')
                },
                'supabase': {
                    'url': os.getenv('SUPABASE_URL', '')
                }
            },
            'secrets': {
                'GITHUB_TOKEN': os.getenv('GITHUB_TOKEN', ''),
                'SUPABASE_KEY': os.getenv('SUPABASE_KEY', ''),
                'VERCEL_TOKEN': os.getenv('VERCEL_TOKEN', ''),
                'VERCEL_PROJECT_ID': os.getenv('VERCEL_PROJECT_ID', '')
            },
            'revenue_targets': {
                'monthly_goal': int(os.getenv('MONTHLY_GOAL', '50000'))
            }
        }

    async def run_agent(self):
        self.running = True
        logger.info("🚀 FMAA BDI Master Agent Starting...")
        cycle_count = 0
        
        while self.running:
            try:
                cycle_count += 1
                logger.info(f"\n🔄 BDI Cycle #{cycle_count}")
                await self.bdi_cycle()
                await asyncio.sleep(30)
            except KeyboardInterrupt:
                logger.info("\n👋 Shutting down BDI Agent...")
                self.running = False
            except Exception as e:
                logger.error(f"❌ Unhandled Error in BDI cycle: {e}")
                await asyncio.sleep(10)

    def _setup_dashboard_routes(self):
        @self.app.route('/')
        def dashboard():
            return render_template_string(
                DASHBOARD_TEMPLATE,
                beliefs=self.belief_system.beliefs,
                desires=self.desire_engine.current_desires,
                intentions=self.intention_system.active_intentions,
                running=self.running
            )
            
        @self.app.route('/api/status')
        def api_status():
            return jsonify({
                'status': 'running' if self.running else 'stopped',
                'beliefs': self.belief_system.beliefs,
                'desires': len(self.desire_engine.current_desires),
                'intentions': len(self.intention_system.active_intentions)
            })
            
        @self.app.route('/api/refresh', methods=['POST'])
        def api_refresh():
            try:
                # Run a single BDI cycle
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.bdi_cycle())
                loop.close()
                return jsonify({'success': True})
            except Exception as e:
                logger.error(f"Error during refresh: {e}")
                return jsonify({'success': False, 'error': str(e)})

    def start_dashboard(self):
        logger.info("🌐 Starting dashboard at http://0.0.0.0:8080")
        self.app.run(host='0.0.0.0', port=8080, debug=False)

    async def bdi_cycle(self):
        logger.info("🔄 Starting BDI Cycle...")
        await self.belief_system.update_beliefs()
        await self.desire_engine.generate_desires()
        await self.intention_system.form_intentions()
        await self.intention_system.execute_intentions()
        logger.info("✅ BDI Cycle Complete")

# Create the master agent instance
master_agent = FMAABDIMaster()
app = master_agent.app

# For Vercel, we need to run a single BDI cycle on startup
try:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(master_agent.bdi_cycle())
    loop.close()
except Exception as e:
    logger.error(f"Error during startup BDI cycle: {e}")

if __name__ == '__main__':
    logger.info("🚀 Starting agent in local mode...")
    dashboard_thread = threading.Thread(target=master_agent.start_dashboard, daemon=True)
    dashboard_thread.start()
    try:
        asyncio.run(master_agent.run_agent())
    except KeyboardInterrupt:
        logger.info("\n👋 Agent stopped.")

