// src/components/Topbar.jsx
import { AppBar, Toolbar, Typography, Box } from "@mui/material";

export default function Topbar() {
  return (
    <AppBar position="static" sx={{ backgroundColor: "#502968ff" }}>
      <Toolbar>
        <Typography variant="h6" sx={{ flexGrow: 1 }}>
          Smart Indexing
        </Typography>
        <Box sx={{ display: "flex", gap: 2 }}>
          {/* You can add icons or profile menu here later */}
        </Box>
      </Toolbar>
    </AppBar>
  );
}
