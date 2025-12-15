import { useState, useRef } from 'react'
import { Send, Image as ImageIcon, X } from 'lucide-react'
import { adkAPI } from '../services/api'
import UrgencyTriageCard from './cards/UrgencyTriageCard'
import DIYFeasibilityCard from './cards/DIYFeasibilityCard'
import CostTransparencyCard from './cards/CostTransparencyCard'
import DesignStudioCard from './cards/DesignStudioCard'

interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  images?: string[]
  data?: any // For structured data like urgency assessment, DIY feasibility, etc.
}

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: '👋 Hi! I\'m your AI renovation assistant powered by Google ADK.\n\n📸 **Upload photos** of your project\n💬 **Describe the issue** or renovation\n🤖 **Get instant analysis** from our AI agents\n\nI can help with emergencies, DIY feasibility, cost estimates, and design ideas!',
    }
  ])
  const [input, setInput] = useState('')
  const [selectedImages, setSelectedImages] = useState<File[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const newFiles = Array.from(e.target.files)
      setSelectedImages(prev => [...prev, ...newFiles])
    }
  }

  const removeImage = (index: number) => {
    setSelectedImages(prev => prev.filter((_, i) => i !== index))
  }

  const handleSend = async () => {
    if (!input.trim() && selectedImages.length === 0) return
    
    setIsLoading(true)

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input || '📸 Uploaded images for analysis',
      images: selectedImages.map(f => URL.createObjectURL(f))
    }
    
    setMessages(prev => [...prev, userMessage])

    // Add loading message
    const loadingId = (Date.now() + 1).toString()
    setMessages(prev => [...prev, {
      id: loadingId,
      role: 'system',
      content: '🤖 Analyzing with ADK agents...'
    }])

    try {
      // Start ADK project
      const newSessionId = await adkAPI.startProject(
        {
          description: input,
          images: selectedImages.length > 0 ? selectedImages : undefined
        },
        // On message from backend
        (message) => {
          console.log('Backend message:', message)
          
          // Remove loading message
          setMessages(prev => prev.filter(m => m.id !== loadingId))

          // Add AI response based on message type
          if (message.type === 'agent_update') {
            const agentMessage: Message = {
              id: Date.now().toString(),
              role: 'assistant',
              content: message.data.message || 'Processing...',
              data: message.data
            }
            setMessages(prev => [...prev, agentMessage])
          }

          if (message.type === 'state_update') {
            // Check for specific agent results
            const state = message.data
            
            // Show urgency assessment if available
            if (state.urgency_assessment) {
              setMessages(prev => [...prev, {
                id: Date.now().toString(),
                role: 'assistant',
                content: 'Here\'s the urgency assessment:',
                data: { type: 'urgency', ...state.urgency_assessment }
              }])
            }

            // Show DIY feasibility if available
            if (state.diy_feasibility) {
              setMessages(prev => [...prev, {
                id: Date.now().toString(),
                role: 'assistant',
                content: 'DIY Feasibility Analysis:',
                data: { type: 'diy', ...state.diy_feasibility }
              }])
            }

            // Show cost transparency if available
            if (state.cost_transparency) {
              setMessages(prev => [...prev, {
                id: Date.now().toString(),
                role: 'assistant',
                content: 'Cost Analysis:',
                data: { type: 'cost', ...state.cost_transparency }
              }])
            }
          }
        },
        // On complete
        () => {
          setIsLoading(false)
          setMessages(prev => prev.filter(m => m.id !== loadingId))
        },
        // On error
        (error) => {
          setIsLoading(false)
          setMessages(prev => prev.filter(m => m.id !== loadingId))
          setMessages(prev => [...prev, {
            id: Date.now().toString(),
            role: 'system',
            content: `❌ Error: ${error}`
          }])
        }
      )

      setSessionId(newSessionId)
      setInput('')
      setSelectedImages([])
      
    } catch (error) {
      setIsLoading(false)
      setMessages(prev => prev.filter(m => m.id !== loadingId))
      console.error('Error:', error)
    }
  }

  return (
    <div className="h-full glass-card flex flex-col">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((message) => (
          <div key={message.id} className="space-y-4 animate-slide-up">
            {/* Message Bubble */}
            {message.role !== 'system' && (
              <div className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-2xl rounded-2xl px-6 py-4 ${
                  message.role === 'user' 
                    ? 'bg-primary-600 text-white' 
                    : 'bg-white/10 border border-white/20'
                }`}>
                  {message.images && message.images.length > 0 && (
                    <div className="grid grid-cols-2 gap-2 mb-3">
                      {message.images.map((img, i) => (
                        <img key={i} src={img} alt="" className="rounded-lg w-full h-32 object-cover" />
                      ))}
                    </div>
                  )}
                  <p className="text-sm leading-relaxed whitespace-pre-line">{message.content}</p>
                </div>
              </div>
            )}

            {/* System messages */}
            {message.role === 'system' && (
              <div className="flex justify-center">
                <div className="bg-white/5 border border-white/10 rounded-lg px-4 py-2 text-sm text-gray-400">
                  {message.content}
                </div>
              </div>
            )}
            
            {/* Smart Cards Based on Data */}
            {message.data?.type === 'urgency' && (
              <div className="animate-fade-in">
                <UrgencyTriageCard data={message.data} />
              </div>
            )}
            
            {message.data?.type === 'diy' && (
              <div className="animate-fade-in">
                <DIYFeasibilityCard data={message.data} />
              </div>
            )}
            
            {message.data?.type === 'cost' && (
              <div className="animate-fade-in">
                <CostTransparencyCard data={message.data} />
              </div>
            )}
            
            {message.data?.type === 'design' && (
              <div className="animate-fade-in">
                <DesignStudioCard data={message.data} />
              </div>
            )}
          </div>
        ))}
      </div>
      
      {/* Image Preview */}
      {selectedImages.length > 0 && (
        <div className="px-6 py-3 border-t border-white/10">
          <div className="flex gap-2 overflow-x-auto">
            {selectedImages.map((file, i) => (
              <div key={i} className="relative flex-shrink-0">
                <img 
                  src={URL.createObjectURL(file)} 
                  alt="" 
                  className="w-20 h-20 object-cover rounded-lg"
                />
                <button
                  onClick={() => removeImage(i)}
                  className="absolute -top-2 -right-2 bg-red-500 rounded-full p-1 hover:bg-red-600"
                >
                  <X size={12} />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* Input Area */}
      <div className="p-6 border-t border-white/10">
        <div className="flex items-center gap-3">
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            multiple
            onChange={handleImageSelect}
            className="hidden"
          />
          
          <button 
            onClick={() => fileInputRef.current?.click()}
            className="p-3 hover:bg-white/10 rounded-lg transition-colors group"
            title="Upload images"
            disabled={isLoading}
          >
            <ImageIcon size={20} className="group-hover:text-primary-400 transition-colors" />
          </button>
          
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && !isLoading && handleSend()}
            placeholder="Describe your renovation or problem..."
            disabled={isLoading}
            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-6 py-3 focus:outline-none focus:border-primary-500 transition-colors placeholder:text-gray-500 disabled:opacity-50"
          />
          
          <button 
            onClick={handleSend}
            disabled={isLoading || (!input.trim() && selectedImages.length === 0)}
            className="btn-primary aspect-square !p-3 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <div className="animate-spin">⏳</div>
            ) : (
              <Send size={20} />
            )}
          </button>
        </div>
        
        <p className="text-xs text-gray-500 mt-2 text-center">
          Upload photos of your project and describe the issue for AI analysis
        </p>
      </div>
    </div>
  )
}
