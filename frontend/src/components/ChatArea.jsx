// src/components/ChatArea.jsx
import { useState, useRef, useEffect } from "react";
import {
  Box,
  TextField,
  IconButton,
  Paper,
  CircularProgress,
  Typography,
  Link,
} from "@mui/material";
import SendIcon from "@mui/icons-material/Send";
import axios from "axios";
import { API_BASE_URL } from "../config";

export default function ChatArea() {
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!query.trim()) return;

    // add user message
    const userMsg = { sender: "user", text: query };
    setMessages((prev) => [...prev, userMsg]);
    setQuery("");
    setLoading(true);

    try {
      const res = await axios.post(`${API_BASE_URL}/ask`, { query });
      const answerObj = res.data.answer || {};

      const botMsg = {
        sender: "bot",
        text: answerObj.answer || "No answer found.",
        sources: answerObj.sources || [],
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: "❌ Error fetching response.", sources: [] },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: "column",
        height: "100%",
        overflow: "hidden",
      }}
    >
      {/* Chat Messages Area */}
      <Box
        sx={{
          flex: 1,
          overflowY: "auto",
          p: 2,
          backgroundColor: "#f5f5f5",
          scrollBehavior: "smooth",
        }}
      >
        {messages.map((msg, i) => (
          <Box
            key={i}
            sx={{
              display: "flex",
              flexDirection: "column",
              alignItems: msg.sender === "user" ? "flex-end" : "flex-start",
              mb: 1.5,
            }}
          >
            <Paper
              sx={{
                p: 1.5,
                backgroundColor: msg.sender === "user" ? "#1976d2" : "#e0e0e0",
                color: msg.sender === "user" ? "white" : "black",
                borderRadius: 2,
                maxWidth: "70%",
              }}
            >
              <Typography variant="body1">{msg.text}</Typography>

              {/* Display Sources (only for bot messages with sources) */}
              {msg.sender === "bot" && msg.sources && msg.sources.length > 0 && (
                <Box sx={{ mt: 1 }}>
                  <Typography
                    variant="caption"
                    sx={{ fontWeight: 600, color: "#424242" }}
                  >
                    Sources:
                  </Typography>
                  {msg.sources.map((src, idx) => (
                    <Box key={idx}>
                      <Link
                        href={src.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        sx={{
                          fontSize: "0.8rem",
                          color: "#1565c0",
                          textDecoration: "none",
                          "&:hover": { textDecoration: "underline" },
                        }}
                      >
                        📄 {src.file}
                      </Link>
                    </Box>
                  ))}
                </Box>
              )}
            </Paper>
          </Box>
        ))}

        {loading && (
          <Box textAlign="center" mt={2}>
            <CircularProgress size={24} />
          </Box>
        )}
        <div ref={chatEndRef} />
      </Box>

      {/* Input Area */}
      <Box
        sx={{
          display: "flex",
          gap: 1,
          p: 1.5,
          borderTop: "1px solid #ccc",
          backgroundColor: "white",
        }}
      >
        <TextField
          fullWidth
          size="small"
          placeholder="Ask a question..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <IconButton color="primary" onClick={handleSend}>
          <SendIcon />
        </IconButton>
      </Box>
    </Box>
  );
}
