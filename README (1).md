# Chat Organizer - TectorAI Assignment

A powerful web application that takes conversations, splits them into semantic blocks, and allows searching through those blocks. Built with React, FastAPI, and OpenAI integration.

## ✨ Features

### Core Features
- **Conversation Input**: Text area for pasting conversations with sample data
- **Dual Categorization Modes**:
  - 🤖 **AI-Powered Analysis**: Uses OpenAI GPT-4o for intelligent semantic categorization
  - 🔍 **Keyword Matching**: Fast, rule-based categorization using predefined keywords
- **Semantic Organization**: Automatically splits conversations into 4-6 thematic blocks
- **Smart Search**: Search and filter blocks by category, keywords, or content with highlighting
- **Visual Separation**: Colorful, vibrant cards with distinct borders for each semantic block
- **Persistence**: Organized blocks persist after page refresh using localStorage

## 🛠️ Tech Stack

### Frontend
- React 19
- Tailwind CSS
- Radix UI components
- Lucide React icons
- Axios for API calls

### Backend
- Python 3.11
- FastAPI
- OpenAI API (GPT-4o)
- MongoDB (optional persistence)
- Motor (async MongoDB driver)

## 📦 Setup

### Prerequisites
- Node.js 18+ and Yarn
- Python 3.11+
- OpenAI API key 

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd chat-organizer
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
```

3. **Frontend Setup**
```bash
cd frontend
yarn install 
```

### Environment Variables

**Backend** (`/app/backend/.env`):
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
OPENAI_API_KEY=your-api-key-here  # Optional: Add your OpenAI key here
```

**Frontend** (`/app/frontend/.env`):
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

## 🚀 Running Locally

### Option 1: Using Supervisor (Recommended)
```bash
# Start both frontend and backend
sudo supervisorctl start all

# Check status
sudo supervisorctl status

# View logs
tail -f /var/log/supervisor/backend.err.log
tail -f /var/log/supervisor/frontend.err.log
```

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start or yarn start
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## 💡 How It Works

### Approach to Semantic Categorization

The application uses a **dual-mode approach** for organizing conversations:

#### 1. AI-Powered Mode (Default)
- Uses OpenAI's GPT-4o model for intelligent semantic analysis
- Analyzes conversation context and identifies distinct topics
- Groups related messages based on thematic similarity
- Generates descriptive category labels and keywords
- **Fallback**: Automatically switches to keyword matching if API fails

#### 2. Keyword Matching Mode
- Fast, rule-based categorization using predefined keywords
- Matches messages against categories like:
  - **Pricing Strategy**: price, cost, pricing, budget, $
  - **Competitor Research**: competitor, competition, market, alternative
  - **Team Building**: team, hire, employee, staff, collaboration
  - **Product Development**: feature, product, build, design
  - **Marketing**: marketing, campaign, ads, promotion
  - **Customer Support**: support, customer, help, issue
  - **Sales**: sales, revenue, deal, client, prospect
  - **Technology**: tech, software, system, platform, API
  - **General Discussion**: catch-all for unmatched messages

### Conversation Parsing
1. Splits input by newlines
2. Identifies speaker patterns: `Speaker: message` or `[Speaker] message`
3. Handles multi-line messages
4. Creates structured Message objects

### Search & Filtering
- Real-time filtering across all blocks
- Searches in: categories, themes, keywords, speakers, and message content
- Highlights matching text with yellow background
- Shows "No results" message when no matches found

## 📱 Features Demonstration

### Desktop View
- Full-width layout with 2-column grid for semantic blocks
- Sticky header with gradient design
- Large, easy-to-read cards with colorful borders
- Smooth hover animations

### Mobile View  
- Single-column responsive layout
- Touch-friendly buttons and inputs
- Optimized font sizes
- Collapsible sections

### Search Highlighting
- Yellow highlight on matched terms
- Filters blocks in real-time
- Case-insensitive matching

## 🔮 Future Improvements

Given more time, I would add:

1. **Enhanced AI Features**
   - Support for multiple AI providers (Claude, Gemini)
   - Custom prompt templates for different use cases
   - Sentiment analysis for each block

2. **Advanced Organization**
   - Drag-and-drop to reorganize blocks
   - Manual editing of categories and themes
   - Merge/split blocks functionality
   - Export to PDF or JSON

3. **Collaboration Features**
   - Share organized conversations via link
   - Real-time collaboration
   - Comments and annotations on blocks

4. **Analytics**
   - Word clouds for each block
   - Conversation flow visualization
   - Speaker participation metrics

5. **Backend Improvements**
   - Database persistence for conversation history
   - User authentication and profiles
   - Rate limiting and caching
   - Batch processing for large conversations

6. **Testing**
   - Unit tests for backend APIs
   - React component tests
   - E2E tests with Playwright
   - Performance benchmarks

## 🧪 Testing

### API Testing
```bash
# Test organize endpoint
curl -X POST "http://localhost:8001/api/organize" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation": "Sarah: Let us talk pricing\\nJohn: I agree",
    "use_ai": true
  }'
```


## 🔑 API Key Configuration

### Using Your Own OpenAI Key
1. Get your API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. Add to `/app/backend/.env`:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   ```
3. Restart backend: `sudo supervisorctl restart backend`

## 📝 License

MIT License 

