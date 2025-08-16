import random
import time
from datetime import datetime, timedelta
from typing import Dict, Any
import json

class RevenueDataSimulator:
    """Simulates real-time revenue and business metrics data"""
    
    def __init__(self):
        self.base_revenue = 15750
        self.target_revenue = 50000
        self.last_update = datetime.now()
        self.trend_direction = 1  # 1 for up, -1 for down
        self.volatility = 0.1  # 10% volatility
        
    def generate_real_time_metrics(self) -> Dict[str, Any]:
        """Generate realistic real-time business metrics"""
        current_time = datetime.now()
        time_diff = (current_time - self.last_update).total_seconds() / 3600  # hours
        
        # Simulate revenue growth/decline
        growth_rate = random.uniform(-0.05, 0.15) * time_diff  # -5% to +15% per hour
        revenue_change = self.base_revenue * growth_rate
        self.base_revenue = max(0, self.base_revenue + revenue_change)
        
        # Add some volatility
        volatility_factor = random.uniform(1 - self.volatility, 1 + self.volatility)
        current_revenue = self.base_revenue * volatility_factor
        
        # Calculate derived metrics
        progress_percentage = (current_revenue / self.target_revenue) * 100
        growth_rate_monthly = ((current_revenue - 15750) / 15750) * 100 if current_revenue > 0 else 0
        
        # Simulate other business metrics
        active_streams = random.randint(2, 8)
        conversion_rate = random.uniform(5.5, 12.8)
        customer_acquisition_cost = random.uniform(35, 65)
        customer_lifetime_value = random.uniform(180, 320)
        
        # Update last update time
        self.last_update = current_time
        
        return {
            'current_month': round(current_revenue, 2),
            'target': self.target_revenue,
            'progress_percentage': round(progress_percentage, 1),
            'growth_rate': round(growth_rate_monthly, 2),
            'active_streams': active_streams,
            'conversion_rate': round(conversion_rate, 2),
            'customer_acquisition_cost': round(customer_acquisition_cost, 2),
            'customer_lifetime_value': round(customer_lifetime_value, 2),
            'last_updated': current_time.isoformat(),
            'trend': 'up' if growth_rate > 0 else 'down',
            'daily_revenue': round(current_revenue / 30, 2),  # Approximate daily revenue
            'weekly_revenue': round(current_revenue / 4, 2),   # Approximate weekly revenue
        }
    
    def get_historical_data(self, days: int = 30) -> list:
        """Generate historical data for the past N days"""
        historical_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            date = base_date + timedelta(days=i)
            # Simulate gradual growth over time
            daily_revenue = 15750 + (i * random.uniform(50, 200))
            historical_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'revenue': round(daily_revenue, 2),
                'growth_rate': round(random.uniform(-2, 8), 2)
            })
            
        return historical_data

class SystemMetricsSimulator:
    """Simulates system health and performance metrics"""
    
    def __init__(self):
        self.base_health = 95
        self.last_check = datetime.now()
        
    def generate_system_metrics(self) -> Dict[str, Any]:
        """Generate realistic system metrics"""
        current_time = datetime.now()
        
        # Simulate system health fluctuations
        health_change = random.uniform(-2, 1)  # Slight tendency to degrade
        self.base_health = max(70, min(100, self.base_health + health_change))
        
        # Generate other system metrics
        cpu_usage = random.uniform(15, 85)
        memory_usage = random.uniform(40, 90)
        disk_usage = random.uniform(25, 75)
        network_latency = random.uniform(10, 150)  # ms
        
        # Simulate active agents
        active_agents = random.randint(3, 12)
        
        # Simulate cloud service status
        services = ['github_actions', 'vercel_api', 'supabase_db', 'huggingface']
        cloud_status = {}
        for service in services:
            # 95% uptime simulation
            cloud_status[service] = random.random() > 0.05
            
        return {
            'system_health': round(self.base_health, 1),
            'cpu_usage': round(cpu_usage, 1),
            'memory_usage': round(memory_usage, 1),
            'disk_usage': round(disk_usage, 1),
            'network_latency': round(network_latency, 1),
            'active_agents': active_agents,
            'cloud_status': cloud_status,
            'uptime_hours': round(random.uniform(24, 720), 1),  # 1-30 days
            'last_updated': current_time.isoformat()
        }

class MarketDataSimulator:
    """Simulates market and competitive data"""
    
    def generate_market_metrics(self) -> Dict[str, Any]:
        """Generate market and competitive metrics"""
        return {
            'market_size': round(random.uniform(1000000, 5000000), 2),
            'market_growth_rate': round(random.uniform(5, 25), 2),
            'competitor_count': random.randint(15, 45),
            'market_share': round(random.uniform(0.1, 2.5), 2),
            'customer_satisfaction': round(random.uniform(7.5, 9.2), 1),
            'nps_score': random.randint(45, 85),
            'churn_rate': round(random.uniform(2, 8), 2),
            'acquisition_channels': {
                'organic': random.randint(25, 45),
                'paid_ads': random.randint(15, 35),
                'referrals': random.randint(10, 25),
                'social_media': random.randint(5, 20),
                'partnerships': random.randint(5, 15)
            }
        }

# Global simulators
revenue_simulator = RevenueDataSimulator()
system_simulator = SystemMetricsSimulator()
market_simulator = MarketDataSimulator()

def get_all_real_time_data() -> Dict[str, Any]:
    """Get all simulated real-time data"""
    return {
        'revenue_metrics': revenue_simulator.generate_real_time_metrics(),
        'system_metrics': system_simulator.generate_system_metrics(),
        'market_metrics': market_simulator.generate_market_metrics(),
        'timestamp': datetime.now().isoformat()
    }

if __name__ == '__main__':
    # Test the simulators
    print("=== Real-time Data Simulation Test ===")
    data = get_all_real_time_data()
    print(json.dumps(data, indent=2))

