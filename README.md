# CV ATS Analyzer

A production-ready web application that analyzes CV (resume) compatibility with job advertisements using Applicant Tracking System (ATS) best practices and AI-powered analysis via Google Gemini API.

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0.0-green)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Features

- **Multi-Format Support**: Upload CVs in PDF, DOC, or DOCX format (up to 15MB)
- **AI-Powered Analysis**: Leverages Google Gemini 2.5 Flash for intelligent CV evaluation
- **Comprehensive Scoring**: Analyzes CVs across 4 key categories:
  - **Searchability**: ATS compatibility and keyword optimization
  - **Hard Skills**: Technical skills matching with job requirements
  - **Soft Skills**: Interpersonal and transferable skills assessment
  - **Recruiter Tips**: Professional presentation and best practices
- **Visual Results**: Color-coded scores, skill pills, and detailed recommendations
- **Accessibility**: WCAG AA compliant with ARIA labels and keyboard navigation
- **Rate Limiting**: IP-based protection (10 analyses per hour)
- **Security**: Comprehensive security headers and session management
- **Production Ready**: Environment-based configuration, health monitoring, error handling

## Technology Stack

- **Backend**: Python 3.8+ with Flask 3.0
- **AI Engine**: Google Gemini API (gemini-2.5-flash model)
- **File Processing**: PyPDF2, pdfplumber, python-docx
- **Frontend**: Vanilla JavaScript, CSS3, HTML5
- **Testing**: pytest with 64 automated tests
- **Session Storage**: Flask sessions with filesystem backend
- **Monitoring**: Built-in health check endpoint

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Google Gemini API key ([Get one here](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd "CV generator"
```

2. **Create and activate virtual environment**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API key
# GEMINI_API_KEY=your-actual-api-key-here
```

5. **Run the application**
```bash
python app.py
```

The application will start at `http://localhost:5000`

## Configuration

### Environment Variables

The application uses environment variables for configuration. See `.env.example` for all available options:

**Required:**
- `SECRET_KEY`: Flask secret key for sessions
- `GEMINI_API_KEY`: Google Gemini API key

**Optional:**
- `FLASK_ENV`: Environment (development/production)
- `FLASK_DEBUG`: Debug mode (True/False)
- `MAX_FILE_SIZE`: Maximum upload size in bytes (default: 15MB)
- `RATE_LIMIT_MAX_REQUESTS`: Max analyses per hour (default: 10)
- `SESSION_LIFETIME`: Session timeout in minutes (default: 30)

### Configuration Files

- **config.py**: Main configuration file (auto-generated from environment variables)
- **config.example.py**: Template configuration file
- **.env**: Environment variables (not in version control)
- **VERSION**: Application version number

## Usage

### Basic Workflow

1. **Upload CV**: Navigate to the upload page and select your CV file (PDF, DOC, or DOCX)
2. **Paste Job Ad**: Copy the job advertisement text and paste it into the text area
3. **Analyze**: Click "Analyze CV" to start the AI-powered analysis
4. **Review Results**: View detailed scores, matched/missing skills, and recommendations

### Keyboard Shortcuts

- `Ctrl/Cmd + Enter`: Submit forms
- `Escape`: Close tooltips and modals
- `Tab`: Navigate through interactive elements

### API Endpoints

- `GET /`: Home page
- `GET /upload`: CV upload page
- `POST /upload`: Handle CV file upload
- `GET /job-input`: Job advertisement input page
- `POST /analyze`: Trigger CV analysis
- `GET /results`: Display analysis results
- `GET /health`: Health check endpoint (monitoring)
- `GET /api/test`: API test endpoint (debug mode only)

## Project Structure

```
CV generator/
├── app.py                      # Main Flask application
├── config.py                   # Configuration (generated from env vars)
├── config.example.py           # Configuration template
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── VERSION                     # Application version
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── DEPLOYMENT.md               # Deployment guide
├── CLAUDE.md                   # AI assistant documentation
├── pytest.ini                  # Test configuration
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   └── js/
│       └── main.js            # Client-side JavaScript
├── templates/
│   ├── base.html              # Base template
│   ├── home.html              # Landing page
│   ├── upload.html            # CV upload page
│   ├── job_input.html         # Job ad input page
│   ├── results.html           # Analysis results page
│   └── errors/                # Error page templates
│       ├── 404.html
│       ├── 413.html
│       ├── 500.html
│       └── generic_error.html
├── utils/
│   ├── ai_client.py           # Gemini API client
│   ├── prompt_builder.py      # Analysis prompt generation
│   ├── response_parser.py     # AI response parsing
│   ├── response_formatter.py  # Results formatting
│   ├── text_extractor.py      # PDF/DOCX text extraction
│   ├── session_helper.py      # Session management
│   ├── scorer.py              # Score calculations
│   ├── logger.py              # Logging configuration
│   ├── error_handlers.py      # Error handling utilities
│   └── rate_limiter.py        # Rate limiting
├── tests/
│   ├── test_prompt_builder.py
│   └── test_response_parser.py
├── uploads/                    # Temporary file storage (auto-cleaned)
└── logs/                       # Application logs
    └── app.log
```

## Testing

### Run All Tests
```bash
# Activate virtual environment first
source venv/bin/activate

# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=utils --cov-report=html
```

### Test Coverage
- 64 automated unit tests
- Covers prompt building, response parsing, and integration
- All tests passing

### Manual Testing Checklist
- Upload valid PDF/DOCX files
- Upload invalid file types
- Upload oversized files (>15MB)
- Test with various job advertisements
- Keyboard navigation
- Screen reader compatibility
- Rate limiting (>10 analyses per hour)

## Development

### Setting Up Development Environment

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run with debug mode
export FLASK_DEBUG=True
python app.py
```

### Code Quality Tools

```bash
# Format code with Black
black app.py utils/ tests/

# Lint with Flake8
flake8 app.py utils/ tests/

# Type check with mypy
mypy app.py utils/

# Run all quality checks
black app.py utils/ tests/ && flake8 app.py utils/ tests/ && mypy app.py utils/
```

### Development Best Practices

- Follow PEP 8 style guidelines
- Add docstrings to all functions and classes
- Write tests for new features
- Update CHANGELOG.md for notable changes
- Never commit sensitive data (API keys, secrets)

## Deployment

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

### Quick Deployment Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Set `FLASK_DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Enable `SESSION_COOKIE_SECURE=True` (requires HTTPS)
- [ ] Set `ENABLE_API_TEST=False`
- [ ] Configure proper logging
- [ ] Set up HTTPS/SSL
- [ ] Configure firewall rules
- [ ] Set up monitoring and alerts
- [ ] Test health check endpoint
- [ ] Configure backup procedures

### Recommended Production Stack

- **Web Server**: Nginx (reverse proxy)
- **WSGI Server**: Gunicorn with 4 workers
- **Platform**: Linux (Ubuntu 22.04 LTS recommended)
- **SSL**: Let's Encrypt (free certificates)
- **Monitoring**: Health check endpoint + external monitoring service

## Security

### Security Features

- **Session Security**: HTTPOnly cookies, secure cookies (HTTPS), CSRF protection
- **File Upload**: Size limits, extension validation, secure filenames
- **Rate Limiting**: IP-based throttling (10 requests/hour)
- **Security Headers**: CSP, HSTS, X-Frame-Options, X-Content-Type-Options
- **Error Handling**: No sensitive information in error messages
- **Input Validation**: Minimum length requirements, file type validation
- **Logging**: Error tracking with unique IDs, no sensitive data logged

### Security Best Practices

- Always use HTTPS in production
- Regularly update dependencies
- Monitor logs for suspicious activity
- Keep API keys in environment variables
- Use strong secret keys
- Enable all security headers
- Regular security audits

## Troubleshooting

### Common Issues

**Problem**: "GEMINI_API_KEY not configured" warning
- **Solution**: Add your API key to `.env` file or `config.py`

**Problem**: File upload fails with 413 error
- **Solution**: File exceeds 15MB limit. Compress PDF or remove images.

**Problem**: "Rate limit exceeded" message
- **Solution**: Wait for rate limit to reset (check error message for time)

**Problem**: No text extracted from PDF
- **Solution**: PDF may be scanned/image-based. Use OCR or convert to text-based PDF.

**Problem**: Tests failing
- **Solution**: Ensure virtual environment is activated and dependencies are installed

**Problem**: Port 5000 already in use
- **Solution**: Change PORT in .env file or stop other application using port 5000

### Debug Mode

Enable debug mode for development:
```bash
export FLASK_DEBUG=True
python app.py
```

**Warning**: Never enable debug mode in production!

### Logs

Application logs are stored in `logs/app.log`. Check logs for detailed error information:
```bash
tail -f logs/app.log
```

## Performance

### Optimization Tips

- CVs are analyzed in ~5-15 seconds depending on complexity
- Files are immediately deleted after text extraction
- Old uploads auto-cleaned every hour
- Session data expires after 30 minutes
- Rate limiting prevents abuse

### Monitoring

Health check endpoint for monitoring:
```bash
curl http://localhost:5000/health
```

Returns:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": 1234567890,
  "services": {
    "gemini_api": "available"
  },
  "system": {
    "disk_free_gb": 50.5,
    "disk_percent_used": 45.2
  }
}
```

## Accessibility

- WCAG AA compliant
- Keyboard navigation support
- Screen reader compatible
- ARIA labels and roles
- Skip to content link
- Focus indicators
- Semantic HTML5

## Changelog

See [VERSION](VERSION) for current version.

### Version 1.0.0 (Current)
- Initial production release
- Full AI-powered CV analysis
- Multi-format file support
- Comprehensive error handling
- Rate limiting and security
- Accessibility features

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Write tests for new features
4. Follow code style guidelines
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Check the [Troubleshooting](#troubleshooting) section
- Review logs in `logs/app.log`
- Open an issue on GitHub

## Acknowledgments

- Google Gemini API for AI analysis
- Flask framework and community
- All contributors and testers

---

**Version**: 1.0.0
**Last Updated**: 2025-11-14
**Maintained by**: [Your Name/Organization]
