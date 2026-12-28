import React from "react";
import ReactDOM from "react-dom/client";

import { ChatWorkspace } from "./components/ChatWorkspace";
import "./styles.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ChatWorkspace />
  </React.StrictMode>,
);
