import { MessageSquare, History, Settings, Plus } from 'lucide-react'

export default function Sidebar() {
  return (
    <div className="w-64 glass-card m-4 p-4 flex flex-col gap-4">
      {/* New Chat Button */}
      <button className="btn-primary flex items-center justify-center gap-2">
        <Plus size={20} />
        New Chat
      </button>
      
      {/* Navigation */}
      <nav className="flex-1 flex flex-col gap-2">
        <button className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-white/10 transition-colors">
          <MessageSquare size={20} />
          <span>Chat</span>
        </button>
        
        <button className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-white/10 transition-colors">
          <History size={20} />
          <span>History</span>
        </button>
        
        <button className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-white/10 transition-colors">
          <Settings size={20} />
          <span>Settings</span>
        </button>
      </nav>
      
      {/* User Section */}
      <div className="pt-4 border-t border-white/10">
        <div className="flex items-center gap-3 px-4 py-2">
          <div className="w-8 h-8 bg-primary-500 rounded-full flex items-center justify-center text-sm font-bold">
            U
          </div>
          <span className="text-sm">User</span>
        </div>
      </div>
    </div>
  )
}
