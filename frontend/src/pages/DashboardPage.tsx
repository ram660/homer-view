import React, { useState, useRef, useEffect } from 'react';
import { MainLayout } from '../components/layout/MainLayout';
import { 
  Send, 
  Paperclip, 
  AlertTriangle,
  Image as ImageIcon,
  Sparkles,
  DollarSign,
  Hammer
} from 'lucide-react';
import { useChatStream } from '../hooks/useChatStream';

export const DashboardPage: React.FC = () => {
  const [inputMessage, setInputMessage] = useState('');
  const [selectedImages, setSelectedImages] = useState<File[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const {
    messages,
    isStreaming,
    sendMessage,
    urgencyAssessment,
    clearUrgency,
    damageItems,
    clearDamage
  } = useChatStream('demo_user_123'); // TODO: Get from auth context

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() && selectedImages.length === 0) return;

    await sendMessage(inputMessage, selectedImages.length > 0 ? selectedImages : undefined);
    setInputMessage('');
    setSelectedImages([]);
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setSelectedImages(Array.from(e.target.files));
    }
  };

  const suggestionCards = [
    {
      icon: <AlertTriangle className="w-5 h-5" />,
      title: "Assess Urgency",
      description: "Is my issue an emergency?",
      prompt: "I have water leaking from my ceiling. Is this an emergency?"
    },
    {
      icon: <Hammer className="w-5 h-5" />,
      title: "DIY Feasibility",
      description: "Can I do this myself?",
      prompt: "Can I install a new kitchen faucet myself?"
    },
    {
      icon: <DollarSign className="w-5 h-5" />,
      title: "Cost Estimate",
      description: "What will this cost?",
      prompt: "How much does it cost to replace hardwood flooring?"
    },
    {
      icon: <Sparkles className="w-5 h-5" />,
      title: "Design Ideas",
      description: "Get inspiration",
      prompt: "Show me modern kitchen design ideas"
    }
  ];

  const getUrgencyColor = (level: string) => {
    const colors = {
      'IMMEDIATE': 'bg-red-50 border-red-500 text-red-900',
      '24_HOURS': 'bg-orange-50 border-orange-500 text-orange-900',
      'THIS_WEEK': 'bg-yellow-50 border-yellow-500 text-yellow-900',
      'PLANNING': 'bg-blue-50 border-blue-500 text-blue-900'
    };
    return colors[level as keyof typeof colors] || 'bg-slate-50 border-slate-500 text-slate-900';
  };

  const getSeverityColor = (severity: string) => {
    const colors = {
      'critical': 'bg-red-100 text-red-700',
      'high': 'bg-orange-100 text-orange-700',
      'moderate': 'bg-yellow-100 text-yellow-700',
      'low': 'bg-blue-100 text-blue-700'
    };
    return colors[severity as keyof typeof colors] || 'bg-slate-100 text-slate-700';
  };

  return (
    <MainLayout showProjectSidebar={true} showContextSidebar={true}>
      <div className="h-screen-minus-header flex flex-col bg-slate-50">
        {/* Urgency Banner */}
        {urgencyAssessment && (
          <div className={`border-l-4 p-4 m-4 rounded-lg shadow-sm ${getUrgencyColor(urgencyAssessment.urgency_level)}`}>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-5 h-5" />
                  <h3 className="font-bold text-lg">
                    Urgency: {urgencyAssessment.urgency_level.replace('_', ' ')}
                  </h3>
                </div>
                {urgencyAssessment.immediate_action && (
                  <p className="font-medium mb-2">{urgencyAssessment.immediate_action}</p>
                )}
                <p className="text-sm opacity-90">{urgencyAssessment.reasoning}</p>
                {urgencyAssessment.red_flags && urgencyAssessment.red_flags.length > 0 && (
                  <div className="mt-2">
                    <p className="text-sm font-semibold mb-1">Red Flags:</p>
                    <ul className="text-sm list-disc list-inside">
                      {urgencyAssessment.red_flags.map((flag, idx) => (
                        <li key={idx}>{flag}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
              <button onClick={clearUrgency} className="text-sm opacity-70 hover:opacity-100">
                ✕
              </button>
            </div>
          </div>
        )}

        {/* Damage Assessment Cards */}
        {damageItems.length > 0 && (
          <div className="m-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-bold text-slate-900">Damage Assessment</h3>
              <button onClick={clearDamage} className="text-sm text-slate-500 hover:text-slate-700">
                Clear
              </button>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {damageItems.map((item, idx) => (
                <div key={idx} className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-semibold text-slate-900">{item.category}</h4>
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getSeverityColor(item.severity)}`}>
                      {item.severity.toUpperCase()}
                    </span>
                  </div>
                  <p className="text-sm text-slate-600 mb-2">{item.description}</p>
                  <div className="flex justify-between items-center text-xs">
                    <span className="text-slate-500">Location: {item.location}</span>
                    <span className="text-slate-400">
                      {(item.confidence * 100).toFixed(0)}% confident
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 ? (
            <div className="max-w-3xl mx-auto">
              <div className="text-center mb-8">
                <h1 className="text-3xl font-bold text-slate-900 mb-2">
                  How can I help with your home project?
                </h1>
                <p className="text-slate-600">
                  Upload photos for damage assessment or ask me anything about home improvement
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {suggestionCards.map((card, idx) => (
                  <button
                    key={idx}
                    onClick={() => setInputMessage(card.prompt)}
                    className="bg-white border border-slate-200 rounded-xl p-4 hover:border-primary-300 hover:shadow-md transition-all text-left group"
                  >
                    <div className="flex items-start gap-3">
                      <div className="w-10 h-10 rounded-lg bg-primary-100 flex items-center justify-center text-primary-600 group-hover:bg-primary-200 transition-colors">
                        {card.icon}
                      </div>
                      <div>
                        <h3 className="font-semibold text-slate-900 mb-1">{card.title}</h3>
                        <p className="text-sm text-slate-600">{card.description}</p>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto space-y-4">
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[80%] rounded-2xl p-4 ${
                      msg.type === 'user'
                        ? 'bg-primary-600 text-white'
                        : 'bg-white border border-slate-200 text-slate-900'
                    }`}
                  >
                    {msg.images && msg.images.length > 0 && (
                      <div className="mb-3 grid grid-cols-2 gap-2">
                        {msg.images.map((img, idx) => (
                          <img
                            key={idx}
                            src={img}
                            alt="Uploaded"
                            className="rounded-lg w-full h-32 object-cover"
                          />
                        ))}
                      </div>
                    )}
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                    <p className={`text-xs mt-2 ${msg.type === 'user' ? 'text-primary-100' : 'text-slate-400'}`}>
                      {msg.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              ))}
              {isStreaming && (
                <div className="flex justify-start">
                  <div className="bg-white border border-slate-200 rounded-2xl p-4">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>
                      <div className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-slate-200 bg-white p-4">
          <div className="max-w-3xl mx-auto">
            {selectedImages.length > 0 && (
              <div className="mb-3 flex gap-2">
                {selectedImages.map((img, idx) => (
                  <div key={idx} className="relative">
                    <img
                      src={URL.createObjectURL(img)}
                      alt="Selected"
                      className="w-16 h-16 rounded-lg object-cover border-2 border-primary-200"
                    />
                    <button
                      onClick={() => setSelectedImages(prev => prev.filter((_, i) => i !== idx))}
                      className="absolute -top-2 -right-2 w-5 h-5 bg-red-500 text-white rounded-full text-xs"
                    >
                      ✕
                    </button>
                  </div>
                ))}
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex gap-2">
              <input
                type="file"
                ref={fileInputRef}
                onChange={handleImageSelect}
                accept="image/*"
                multiple
                className="hidden"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="p-3 hover:bg-slate-100 rounded-xl transition-colors"
              >
                <Paperclip className="w-5 h-5 text-slate-600" />
              </button>
              
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Ask about your home project or upload photos..."
                className="flex-1 px-4 py-3 border border-slate-200 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all"
                disabled={isStreaming}
              />
              
              <button
                type="submit"
                disabled={isStreaming || (!inputMessage.trim() && selectedImages.length === 0)}
                className="px-6 py-3 bg-primary-600 text-white rounded-xl hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
              >
                <Send className="w-5 h-5" />
                Send
              </button>
            </form>
          </div>
        </div>
      </div>
    </MainLayout>
  );
};
