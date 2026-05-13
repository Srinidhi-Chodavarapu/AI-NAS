import { useState, useEffect } from "react";
import {
  Box,
  Paper,
  Typography,
  Button,
  LinearProgress,
  List,
  ListItem,
  ListItemText,
} from "@mui/material";
import CloudUploadIcon from "@mui/icons-material/CloudUpload";
import axios from "axios";
import { API_BASE_URL } from "../config";

export default function UploadsArea() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [uploadedFiles, setUploadedFiles] = useState([]);

  useEffect(() => {
    fetchFiles();
  }, []);

  const fetchFiles = async () => {
    try {
      // you can expose an endpoint like /api/files to list uploaded docs
      const res = await axios.get(`${API_BASE_URL}/files`);
      setUploadedFiles(res.data.files || []);
    } catch {
      console.warn("Could not fetch file list (endpoint optional).");
    }
  };

  const handleFileSelect = (e) => {
    setSelectedFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (evt) => {
          const percent = Math.round((evt.loaded * 100) / evt.total);
          setProgress(percent);
        },
      });
      setSelectedFile(null);
      fetchFiles();
      alert("✅ File uploaded and embeddings started!");
    } catch (err) {
      alert("❌ Upload failed!");
    } finally {
      setUploading(false);
      setProgress(0);
    }
  };

  return (
    <Box sx={{ p: 3, height: "100%", overflowY: "auto" }}>
      <Typography variant="h6" gutterBottom>
        Upload Documents
      </Typography>

      <Paper
        variant="outlined"
        sx={{
          p: 3,
          textAlign: "center",
          borderStyle: "dashed",
          borderColor: "#90caf9",
          backgroundColor: "#f8f9fa",
        }}
      >
        <input
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleFileSelect}
          style={{ display: "none" }}
          id="upload-input"
        />
        <label htmlFor="upload-input">
          <Button
            variant="contained"
            component="span"
            startIcon={<CloudUploadIcon />}
            sx={{ mb: 2 }}
          >
            Choose File
          </Button>
        </label>
        <Typography variant="body2" sx={{ mb: 1 }}>
          {selectedFile ? selectedFile.name : "No file selected"}
        </Typography>
        {uploading && <LinearProgress variant="determinate" value={progress} />}
        <Button
          variant="contained"
          color="success"
          disabled={!selectedFile || uploading}
          onClick={handleUpload}
          sx={{ mt: 2 }}
        >
          Upload
        </Button>
      </Paper>

      <Typography variant="h6" sx={{ mt: 4 }}>
        Uploaded Files
      </Typography>
      <List>
        {uploadedFiles.length > 0 ? (
          uploadedFiles.map((f, i) => (
            <ListItem
              key={i}
              button
              component="a"
              href={f.url || "#"}
              target="_blank"
            >
              <ListItemText primary={f.name} secondary={f.size} />
            </ListItem>
          ))
        ) : (
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            No files found.
          </Typography>
        )}
      </List>
    </Box>
  );
}
