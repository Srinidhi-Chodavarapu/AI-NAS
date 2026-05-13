// src/components/Sidebar.jsx
import { Box, List, ListItemButton, ListItemIcon, ListItemText } from "@mui/material";
import ChatIcon from "@mui/icons-material/Chat";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import SettingsIcon from "@mui/icons-material/Settings";

export default function Sidebar({ selected, setSelected }) {
  const items = [
    { text: "Chat", icon: <ChatIcon /> },
    { text: "Uploads", icon: <UploadFileIcon /> },
    { text: "Settings", icon: <SettingsIcon /> },
  ];

  return (
    <Box
      sx={{
        width: 220,
        height: "100vh",
        backgroundColor: "#502968ff",
        color: "white",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Box sx={{ p: 2, textAlign: "center", fontWeight: "bold", fontSize: "1.3rem" }}>
        Smart Indexing
      </Box>
      <List>
        {items.map((item) => (
          <ListItemButton
            key={item.text}
            selected={selected === item.text}
            onClick={() => setSelected(item.text)}
            sx={{
              color: "white",
              "&.Mui-selected": { backgroundColor: "#502968ff" },
            }}
          >
            <ListItemIcon sx={{ color: "white" }}>{item.icon}</ListItemIcon>
            <ListItemText primary={item.text} />
          </ListItemButton>
        ))}
      </List>
    </Box>
  );
}
