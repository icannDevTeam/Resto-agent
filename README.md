# 🍽️ Claude-Powered Culinary Agent

An intelligent restaurant recommendation system powered by Claude AI, featuring a goofy personality, database integration, and Google Places API for photos and reviews.

## ✨ Features

- 🤖 **Claude AI Integration**: Intelligent, conversational restaurant recommendations
- 🎭 **Personality**: Goofy, fun assistant that calls you by name
- 💾 **Database**: PostgreSQL with restaurant data and promotions
- 📸 **Google Places**: Real-time photos and reviews
- 🎨 **Modern UI**: Dark mode interface with animations
- ⚡ **Interactive**: Live API calls with user-friendly buttons

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL database
- Claude API key (from [Anthropic Console](https://console.anthropic.com/))
- Google Places API key (from [Google Cloud Console](https://console.cloud.google.com/))

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd culinary-agent-v0
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your actual API keys:
   ```env
   ANTHROPIC_API_KEY=your_claude_api_key_here
   GOOGLE_PLACES_API_KEY=your_google_places_api_key_here
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   ```

5. **Initialize database**
   ```bash
   python init_db.py
   ```

6. **Run the server**
   ```bash
   python standalone_server.py
   ```

7. **Open your browser**
   Visit `http://localhost:8000`

## 🔧 Configuration

### Database Setup

The application uses PostgreSQL. Update your `.env` file with database credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=culinary_db
```

### API Keys

#### Claude AI
1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Create an account and generate an API key
3. Add to `.env`: `ANTHROPIC_API_KEY=your_key_here`

#### Google Places
1. Visit [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable Places API
3. Generate an API key
4. Add to `.env`: `GOOGLE_PLACES_API_KEY=your_key_here`

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────┐
│   Frontend      │ ── │   Server     │ ── │  Claude AI  │
│ (HTML/JS/CSS)   │    │ (Python)     │    │   (API)     │
└─────────────────┘    └──────────────┘    └─────────────┘
                              │
                    ┌──────────────┐    ┌─────────────┐
                    │ PostgreSQL   │    │ Google      │
                    │ Database     │    │ Places API  │
                    └──────────────┘    └─────────────┘
```

## 📁 Project Structure

```
culinary-agent-v0/
├── 🔒 .env                     # Environment variables (not in git)
├── 📄 .env.example             # Environment template
├── 🤖 claude_agent.py          # Claude AI integration
├── 💾 database.py              # Database connection
├── 🌐 standalone_server.py     # HTTP server
├── 🎨 test_interface.html      # Frontend UI
├── 📊 models.py                # Data models
├── 🔍 google_places.py         # Google Places API
├── 🌱 init_db.py               # Database initialization
├── 📦 requirements.txt         # Python dependencies
└── 📖 README.md                # This file
```

## 🎯 Usage

1. **Start a conversation**: Type any message to begin
2. **Get recommendations**: Ask for restaurant suggestions
3. **View photos**: Click photo buttons for restaurant images
4. **Read reviews**: Click review buttons for customer feedback
5. **Enjoy the personality**: The agent will respond with humor and food puns!

## 🛠️ Development

### Running in Development Mode

```bash
# For FastAPI version (if debugging server issues)
python run_server.py

# For standalone version (recommended)
python standalone_server.py
```

### Testing

```bash
# Test Claude API connection
python test_claude_api.py

# Test database connection
python test_db.py
```

## 🚀 Deployment

### Using Docker

```bash
docker-compose up -d
```

### Manual Deployment

1. Set up PostgreSQL database
2. Configure environment variables
3. Run database migrations
4. Start the server

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## ⚠️ Security Notes

- Never commit `.env` files
- Keep API keys secure
- Use environment variables for all secrets
- Review `.gitignore` before committing

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Anthropic](https://www.anthropic.com/) for Claude AI
- [Google Places API](https://developers.google.com/maps/documentation/places/web-service)
- [Tailwind CSS](https://tailwindcss.com/) for styling
- [FastAPI](https://fastapi.tiangolo.com/) for API framework

## 🆘 Troubleshooting

### Common Issues

**Server won't start**
- Check if port 8000 is available
- Verify database connection
- Ensure all environment variables are set

**Claude API errors**
- Verify API key is correct
- Check API quota/billing
- Ensure internet connection

**Database connection failed**
- Check PostgreSQL is running
- Verify credentials in `.env`
- Ensure database exists

**Google Places not working**
- Verify API key is valid
- Check API is enabled in Google Cloud Console
- Ensure billing is set up

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section
2. Review logs for error messages
3. Open an issue on GitHub
4. Include error messages and steps to reproduce

---

Made with ❤️ and 🍕 for food lovers everywhere!