// src/App.jsx
import { useState } from "react";
import { Box } from "@mui/material";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import ChatArea from "./components/ChatArea";
import UploadsArea from "./components/UploadsArea";

export default function App() {
  const [selected, setSelected] = useState("Chat");

  return (
    <Box
      sx={{
        display: "flex",
        height: "100vh", // ✅ take full viewport height
        width: "100vw",  // ✅ fill width
        overflow: "hidden", // prevent scrollbars on the app frame
      }}
    >
      {/* Sidebar */}
      <Sidebar selected={selected} setSelected={setSelected} />

      {/* Main Content */}
      <Box
        sx={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          height: "100%",
          overflow: "hidden",
        }}
      >
        <Topbar />
        <Box
          sx={{
            flex: 1,
            overflow: "auto", // only inner content scrolls
            backgroundColor: "#f5f5f5",
          }}
        >
          {selected === "Chat" && <ChatArea />}
          {selected === "Uploads" && <UploadsArea />}
          {selected === "Settings" && (
            <Box p={3}>⚙️ Settings page placeholder</Box>
          )}
        </Box>
      </Box>
    </Box>
  );
}
