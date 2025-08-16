# FMAA BDI Agent v1

A sophisticated Belief-Desire-Intention (BDI) agent system for automated business intelligence and revenue optimization.

## 🚀 Features

- **Real-time BDI Architecture**: Implements a complete Belief-Desire-Intention cognitive framework
- **Live Revenue Tracking**: Real-time simulation of business metrics and KPIs
- **Intelligent Decision Making**: Autonomous goal generation and action planning
- **Cloud Integration**: Support for GitHub Actions, Vercel, and Supabase
- **Interactive Dashboard**: Web-based monitoring and control interface
- **Auto-scaling**: Intelligent agent deployment and resource management

## 🏗️ Architecture

### Core Components

1. **Belief System**: Monitors system health, revenue metrics, and cloud services
2. **Desire Engine**: Generates goals based on current beliefs and targets
3. **Intention System**: Plans and executes actions to achieve desires
4. **Data Simulator**: Provides realistic real-time business data
5. **Dashboard**: Flask-based web interface for monitoring

### BDI Cycle

```
Beliefs (Current State) → Desires (Goals) → Intentions (Actions) → Execution → Update Beliefs
```

## 📊 Dashboard Features

- **Real-time Metrics**: Live revenue, growth rate, conversion metrics
- **System Health**: CPU usage, memory, network latency
- **Cloud Status**: GitHub, Vercel, Supabase connectivity
- **BDI State**: Current beliefs, desires, and intentions
- **Auto-refresh**: Updates every 30 seconds
- **Manual Refresh**: On-demand data updates

## 🛠️ Installation & Setup

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/Aff245/fmaa-bdi-v1.git
   cd fmaa-bdi-v1
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access dashboard**
   Open http://localhost:8080 in your browser

### Vercel Deployment

1. **Configure environment variables** (optional):
   - `GITHUB_TOKEN`: For GitHub Actions integration
   - `SUPABASE_URL`: For database integration
   - `SUPABASE_KEY`: Supabase API key
   - `VERCEL_TOKEN`: For deployment automation
   - `MONTHLY_GOAL`: Revenue target (default: 50000)

2. **Deploy to Vercel**
   ```bash
   vercel --prod
   ```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GITHUB_OWNER` | GitHub username/organization | No |
| `GITHUB_REPO` | Repository name | No |
| `GITHUB_TOKEN` | GitHub API token | No |
| `SUPABASE_URL` | Supabase project URL | No |
| `SUPABASE_KEY` | Supabase API key | No |
| `VERCEL_TOKEN` | Vercel API token | No |
| `VERCEL_PROJECT_ID` | Vercel project ID | No |
| `MONTHLY_GOAL` | Revenue target | No |

### Data Sources

- **Primary**: Supabase database (if configured)
- **Fallback**: Real-time data simulator
- **Simulator Features**: 
  - Realistic revenue fluctuations
  - Market metrics simulation
  - System health monitoring
  - Cloud service status

## 📈 Metrics & KPIs

### Revenue Metrics
- Current month revenue
- Growth rate percentage
- Daily/weekly revenue
- Progress towards target
- Active revenue streams
- Conversion rates
- Customer acquisition cost
- Customer lifetime value

### System Metrics
- System health percentage
- CPU/Memory/Disk usage
- Network latency
- Active agents count
- Uptime tracking

### Market Metrics
- Market size and growth
- Competitor analysis
- Market share
- Customer satisfaction
- NPS scores
- Churn rates

## 🤖 BDI Logic

### Belief Updates
- System resource monitoring
- Cloud service health checks
- Revenue data fetching
- Performance metrics collection

### Desire Generation
- Revenue optimization goals
- Agent scaling requirements
- System health targets
- Performance improvements

### Intention Execution
- GitHub workflow triggers
- Vercel deployments
- System optimizations
- Resource scaling

## 🔄 API Endpoints

- `GET /` - Dashboard interface
- `GET /api/status` - System status JSON
- `POST /api/refresh` - Manual data refresh

## 🚀 Deployment Options

### 1. Vercel (Recommended)
- Automatic scaling
- Global CDN
- Environment variable support
- Continuous deployment

### 2. Local/VPS
- Full control
- Custom configurations
- Direct database access
- Development testing

### 3. Termux (Android)
- Mobile deployment
- Background processing
- Wake lock support
- Notification integration

## 🔍 Monitoring & Debugging

### Logs
- Structured logging with levels
- BDI cycle tracking
- API call monitoring
- Error reporting

### Health Checks
- Service connectivity tests
- Resource usage monitoring
- Performance metrics
- Failure detection

## 🛡️ Security

- CORS enabled for cross-origin requests
- Environment variable protection
- API token security
- Input validation

## 📝 Development

### Project Structure
```
fmaa-bdi-v1/
├── app.py              # Main Flask application
├── data_simulator.py   # Real-time data simulation
├── main.py            # Entry point
├── requirements.txt   # Python dependencies
├── vercel.json       # Vercel configuration
├── src/              # Source code directory
├── termux_scripts/   # Android/Termux scripts
└── README.md         # This file
```

### Adding Features
1. Extend belief system for new data sources
2. Add desire types for new goals
3. Implement intention handlers for new actions
4. Update dashboard for new metrics

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/Aff245/fmaa-bdi-v1/issues)
- Documentation: Check this README
- Logs: Monitor application logs for debugging

## 🎯 Roadmap

- [ ] Machine learning integration
- [ ] Advanced analytics dashboard
- [ ] Multi-agent coordination
- [ ] Real-time notifications
- [ ] Mobile app interface
- [ ] Advanced deployment options
- [ ] Performance optimizations
- [ ] Enhanced security features

---

**FMAA BDI Agent v1** - Intelligent Business Automation System

