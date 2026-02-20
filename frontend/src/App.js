import { useState, useEffect } from "react";
import "@/App.css";
import axios from "axios";
import { Search, Sparkles, MessageSquare, Loader2, AlertCircle, Moon, Sun, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const SAMPLE_CONVERSATION = `Sarah: Hey team, we need to talk about our pricing model for the new feature.
John: Yeah, I've been thinking about that. What are competitors charging?
Sarah: Most are between $29-$49 per month for similar features.
Mike: We should also discuss hiring a new developer for the backend.
John: Good point. We need someone with Python experience.
Sarah: Back to pricing - I think we could start at $39 and see how it goes.
Emily: What about our marketing strategy for the launch?
Mike: I was thinking we could run some social media campaigns.
John: The current API is having some performance issues we need to fix.
Sarah: Let's make sure our customer support team is ready for launch.
Emily: We should create a landing page with clear pricing information.
Mike: I'll reach out to some candidates on LinkedIn this week.`;

function App() {
  const [conversation, setConversation] = useState("");
  const [blocks, setBlocks] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [useAI, setUseAI] = useState(true);
  const [method, setMethod] = useState("");
  const [theme, setTheme] = useState("light");

  /* Load theme and data from localStorage on mount
  useEffect(() => {
    const savedTheme = localStorage.getItem("theme") || "light";
    setTheme(savedTheme);
    document.documentElement.setAttribute("data-theme", savedTheme);

    const saved = localStorage.getItem("organizedBlocks");
    const savedMethod = localStorage.getItem("organizationMethod");
    if (saved) {
      try {
        setBlocks(JSON.parse(saved));
        setMethod(savedMethod || "");
      } catch (e) {
        console.error("Failed to load saved blocks", e);
      }
    }
  }, []);

  const toggleTheme = () => {
    const newTheme = theme === "light" ? "dark" : "light";
    setTheme(newTheme);
    localStorage.setItem("theme", newTheme);
    document.documentElement.setAttribute("data-theme", newTheme);
  };
*/
  const handleOrganize = async () => {
    if (!conversation.trim()) {
      setError("Please enter a conversation to organize");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await axios.post(`${API}/organize`, {
        conversation: conversation,
        use_ai: useAI,
      });

      setBlocks(response.data.blocks);
      setMethod(response.data.method);

      localStorage.setItem("organizedBlocks", JSON.stringify(response.data.blocks));
      localStorage.setItem("organizationMethod", response.data.method);
    } catch (err) {
      console.error("Error organizing conversation:", err);
      setError(
        err.response?.data?.detail ||
          "Failed to organize conversation. Please check your API key in backend/.env"
      );
    } finally {
      setLoading(false);
    }
  };

  const loadSample = () => {
    setConversation(SAMPLE_CONVERSATION);
  };

  const filteredBlocks = blocks.filter((block) => {
    if (!searchQuery) return true;

    const query = searchQuery.toLowerCase();
    return (
      block.category.toLowerCase().includes(query) ||
      block.theme.toLowerCase().includes(query) ||
      block.keywords.some((kw) => kw.toLowerCase().includes(query)) ||
      block.messages.some(
        (msg) =>
          msg.speaker.toLowerCase().includes(query) ||
          msg.content.toLowerCase().includes(query)
      )
    );
  });

  const highlightText = (text) => {
    if (!searchQuery) return text;

    const regex = new RegExp(`(${searchQuery})`, "gi");
    const parts = text.split(regex);

    return parts.map((part, i) =>
      regex.test(part) ? (
        <span key={i} className="highlight-text">
          {part}
        </span>
      ) : (
        part
      )
    );
  };

  return (
    <div className="app-container">
      {/* Animated background blobs */}
      <div className="background-blobs">
        <div className="blob blob-1"></div>
        <div className="blob blob-2"></div>
        <div className="blob blob-3"></div>
      </div>

      {/* Header */}
      <header className="app-header animate-slide-down">
        <div className="container">
          <div className="header-content">
            <div className="logo-section animate-fade-in">
              <div className="logo-icon">
                <MessageSquare className="icon" />
              </div>
              <div className="logo-text">
                <h1 className="logo-title">
                  Chat Organizer
                </h1>
                <p className="logo-subtitle">Semantic conversation analysis</p>
              </div>
            </div>
            <div className="header-actions">
              
            
              <Badge variant="secondary" className="badge-animated hidden sm:flex">
                TectorAI Assignment
              </Badge>
            </div>
          </div>
        </div>
      </header>

      <main className="main-content">
        {/* Input Section */}
        <Card className="input-card animate-slide-up" data-testid="input-card">
          <CardHeader className="card-header-gradient">
            <div className="card-header-content">
              <CardTitle className="card-title animate-fade-in">
                <Zap className="w-6 h-6 mr-2 animate-pulse" />
                Paste Your Conversation
              </CardTitle>
              <Button
                onClick={loadSample}
                variant="outline"
                size="sm"
                className="load-sample-btn"
                data-testid="load-sample-btn"
              >
                Load Sample
              </Button>
            </div>
            <CardDescription className="card-description">
              Enter or paste a conversation to analyze and organize into semantic blocks
            </CardDescription>
          </CardHeader>
          <CardContent className="card-content">
            <Textarea
              placeholder="Sarah: Hey team, let's discuss our pricing strategy...\nJohn: I agree, we should analyze competitors first..."
              value={conversation}
              onChange={(e) => setConversation(e.target.value)}
              className="conversation-textarea"
              data-testid="conversation-input"
            />

            <div className="controls-section">
              <div className="ai-toggle-container">
                <Switch
                  id="ai-mode"
                  checked={useAI}
                  onCheckedChange={setUseAI}
                  data-testid="ai-toggle"
                />
                <Label htmlFor="ai-mode" className="ai-toggle-label">
                  <Sparkles className="w-4 h-4 animate-pulse" />
                  <span className="font-medium">
                    AI-Powered Analysis {useAI ? "(ON)" : "(OFF)"}
                  </span>
                </Label>
              </div>

              <Button
                onClick={handleOrganize}
                disabled={loading || !conversation.trim()}
                size="lg"
                className="organize-btn"
                data-testid="organize-btn"
              >
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Organizing...
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-2 h-5 w-5 animate-bounce" />
                    Ingest & Organize
                  </>
                )}
              </Button>
            </div>

            {error && (
              <Alert variant="destructive" className="error-alert animate-shake" data-testid="error-alert">
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>

        {/* Results Section */}
        {blocks.length > 0 && (
          <div className="results-section animate-fade-in" data-testid="results-section">
            {/* Search Box */}
            <Card className="search-card animate-slide-up" style={{animationDelay: '0.1s'}}>
              <CardContent className="search-content">
                <div className="search-container">
                  <Search className="search-icon" />
                  <Input
                    placeholder="Search blocks by category, keywords, or content..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="search-input"
                    data-testid="search-input"
                  />
                </div>
              </CardContent>
            </Card>

            {/* Method Badge */}
            {method && (
              <div className="method-badge-container animate-fade-in" style={{animationDelay: '0.2s'}}>
                <Badge variant="outline" className="method-badge">
                  <Sparkles className="w-4 h-4 mr-2" />
                  Organized using: {method}
                </Badge>
              </div>
            )}

            {/* Semantic Blocks */}
            <div className="blocks-grid">
              {filteredBlocks.map((block, index) => (
                <Card
                  key={index}
                  className="block-card animate-scale-in"
                  style={{
                    borderColor: `hsl(${(index * 360) / filteredBlocks.length}, 70%, 60%)`,
                    animationDelay: `${index * 0.1}s`
                  }}
                  data-testid={`block-${index}`}
                >
                  <CardHeader
                    className="block-header"
                    style={{
                      background: `linear-gradient(135deg, hsl(${(index * 360) / filteredBlocks.length}, 80%, 95%), hsl(${(index * 360) / filteredBlocks.length + 30}, 80%, 95%))`,
                    }}
                  >
                    <CardTitle className="block-title" data-testid={`block-title-${index}`}>
                      {highlightText(block.category)}
                    </CardTitle>
                    <CardDescription className="block-description">
                      {highlightText(block.theme)}
                    </CardDescription>
                    {block.keywords.length > 0 && (
                      <div className="keywords-container">
                        {block.keywords.map((keyword, kidx) => (
                          <Badge
                            key={kidx}
                            variant="secondary"
                            className="keyword-badge"
                            style={{
                              backgroundColor: `hsl(${(index * 360) / filteredBlocks.length}, 60%, 90%)`,
                              color: `hsl(${(index * 360) / filteredBlocks.length}, 60%, 30%)`,
                            }}
                          >
                            {highlightText(keyword)}
                          </Badge>
                        ))}
                      </div>
                    )}
                  </CardHeader>
                  <CardContent className="block-content">
                    <div className="messages-container">
                      {block.messages.map((msg, midx) => (
                        <div
                          key={midx}
                          className="message-bubble"
                          data-testid={`message-${index}-${midx}`}
                        >
                          <p className="message-speaker">
                            {highlightText(msg.speaker)}
                          </p>
                          <p className="message-content">
                            {highlightText(msg.content)}
                          </p>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {filteredBlocks.length === 0 && (
              <Card className="no-results-card animate-fade-in">
                <CardContent className="no-results-content">
                  <AlertCircle className="no-results-icon" />
                  <p className="no-results-title">No blocks match your search</p>
                  <p className="no-results-text">Try a different search term</p>
                </CardContent>
              </Card>
            )}
          </div>
        )}

        {/* Empty State */}
        {blocks.length === 0 && !loading && (
          <Card className="empty-state-card animate-fade-in">
            <CardContent className="empty-state-content">
              <MessageSquare className="empty-state-icon" />
              <h3 className="empty-state-title">
                No Conversation Organized Yet
              </h3>
              <p className="empty-state-text">
                Paste a conversation above and click "Ingest & Organize" to get started
              </p>
            </CardContent>
          </Card>
        )}
      </main>

      {/* Footer */}
      <footer className="app-footer animate-fade-in">
        <div className="container">
          <p className="footer-text">
           • Chat Organizer with Semantic Analysis || 2026
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;