import { useState, useEffect } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getGmailStatus, disconnectGmail, getGmailConnectUrl } from "../api/gmail";

// ── Tool card config — add new tools here only ────────────────────────────────
const TOOLS = [
  {
    id: "gmail",
    name: "Gmail",
    description: "Read, search, and send emails via your Google account.",
    icon: (
      <svg className="w-7 h-7" viewBox="0 0 24 24" fill="none">
        <path d="M20 4H4C2.9 4 2 4.9 2 6v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2z" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
        <path d="M2 6l10 7 10-7" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
      </svg>
    ),
    color: "text-red-400",
    bg: "bg-red-500/10",
    border: "border-red-500/20",
    getStatus: getGmailStatus,
    disconnect: disconnectGmail,
    getConnectUrl: getGmailConnectUrl,
    authType: "oauth",   // oauth = browser redirect | apikey = modal form
  },
  // ── Add more tools below ───────────────────────────────────────────────────
  // {
  //   id: "outlook",
  //   name: "Outlook",
  //   description: "Manage your Microsoft 365 emails.",
  //   icon: ...,
  //   color: "text-blue-400",
  //   bg: "bg-blue-500/10",
  //   border: "border-blue-500/20",
  //   getStatus: getOutlookStatus,
  //   disconnect: disconnectOutlook,
  //   getConnectUrl: getOutlookConnectUrl,
  //   authType: "oauth",
  // },
];


function ToolCard({ tool }) {
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(true);
  const [acting, setActing] = useState(false);

  useEffect(() => {
    tool.getStatus()
      .then((res) => setConnected(res.data.connected))
      .catch(() => setConnected(false))
      .finally(() => setLoading(false));
  }, [tool]);

  const handleConnect = async () => {
    setActing(true);
    try {
      const res = await tool.getConnectUrl();
      window.location.href = res.data.authorization_url;
    } catch {
      setActing(false);
    }
  };

  const handleDisconnect = async () => {
    setActing(true);
    try {
      await tool.disconnect();
      setConnected(false);
    } finally {
      setActing(false);
    }
  };

  return (
    <div className={`rounded-2xl border ${tool.border} bg-gray-900 p-6 flex flex-col gap-4`}>
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className={`w-12 h-12 rounded-xl ${tool.bg} ${tool.color} flex items-center justify-center`}>
          {tool.icon}
        </div>
        <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${
          loading
            ? "bg-gray-800 text-gray-500"
            : connected
            ? "bg-green-500/10 text-green-400 border border-green-500/20"
            : "bg-gray-800 text-gray-500 border border-gray-700"
        }`}>
          {loading ? "Checking..." : connected ? "Connected" : "Not connected"}
        </span>
      </div>

      {/* Info */}
      <div>
        <h3 className="text-white font-semibold text-lg">{tool.name}</h3>
        <p className="text-gray-400 text-sm mt-1">{tool.description}</p>
      </div>

      {/* Action */}
      <div className="mt-auto pt-2">
        {connected ? (
          <button
            onClick={handleDisconnect}
            disabled={acting}
            className="w-full text-sm border border-gray-700 hover:border-red-500/50 hover:text-red-400 text-gray-400 rounded-xl py-2.5 transition disabled:opacity-50"
          >
            {acting ? "Disconnecting..." : "Disconnect"}
          </button>
        ) : (
          <button
            onClick={handleConnect}
            disabled={acting || loading}
            className={`w-full text-sm ${tool.bg} ${tool.color} border ${tool.border} hover:opacity-80 rounded-xl py-2.5 font-medium transition disabled:opacity-50`}
          >
            Connect {tool.name}
          </button>
        )}
      </div>
    </div>
  );
}


export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      {/* Navbar */}
      <header className="border-b border-gray-800 bg-gray-900 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center font-bold text-sm">
            U
          </div>
          <span className="font-semibold">Unified Platform</span>
        </div>

        <nav className="flex items-center gap-6">
          <Link
            to="/dashboard"
            className="text-sm text-white font-medium border-b-2 border-indigo-500 pb-0.5"
          >
            Dashboard
          </Link>
          <Link
            to="/chat"
            className="text-sm text-gray-400 hover:text-white transition"
          >
            Chat
          </Link>
        </nav>

        <div className="flex items-center gap-4">
          <span className="text-gray-400 text-sm hidden sm:block">{user?.email}</span>
          <button
            onClick={handleLogout}
            className="text-sm text-gray-400 hover:text-white border border-gray-700 hover:border-gray-500 rounded-lg px-3 py-1.5 transition"
          >
            Logout
          </button>
        </div>
      </header>

      {/* Content */}
      <main className="max-w-5xl mx-auto px-6 py-10">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-white">Integrations</h1>
          <p className="text-gray-400 mt-1">
            Connect your tools to use them in the chat.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {TOOLS.map((tool) => (
            <ToolCard key={tool.id} tool={tool} />
          ))}
        </div>
      </main>
    </div>
  );
}
