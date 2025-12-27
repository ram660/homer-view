/**
 * ChatStudioPage - Enhanced AI Chat Interface
 * Phase 2: Redesigned with thinking process, streaming, and artifacts
 */

import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { AppShell } from '../components/layout/AppShell';
import { Send, Paperclip, X, Sparkles, AlertTriangle, Hammer, DollarSign } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useChatStream, type ChatMessage as ChatMessageType } from '../hooks/useChatStream';
import { ChatMessage } from '../components/ui/ChatMessage';
import { ThinkingBubble, type ThinkingStep } from '../components/ui/ThinkingBubble';
import { SkeletonChatMessage } from '../components/ui/SkeletonLoader';
import { useUIStore } from '../stores/uiStore';
import { useSessionStore } from '../stores/sessionStore';
import { staggerContainer, fadeInUp } from '../styles/animations';
import { ErrorBoundary } from '../components/shared';
import {
    AIBadge,
    AIStreamingIndicator,
    AILiveRegion,
    AIKeyboardShortcutsHelp
} from '../components/ui';
import {
    useAIKeyboardShortcuts,
    useAIStreamingAccessibility,
    type AIKeyboardShortcut
} from '../hooks/useAIAccessibility';
import type { RecommendationButton } from '../services/api';

const ChatStudioPageContent: React.FC = () => {
    const [inputMessage, setInputMessage] = useState('');
    const [selectedImages, setSelectedImages] = useState<File[]>([]);
    const [thinkingSteps, setThinkingSteps] = useState<ThinkingStep[]>([]);
    const [showShortcutsHelp, setShowShortcutsHelp] = useState(false);
    const [announcementMessage, setAnnouncementMessage] = useState('');
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const navigate = useNavigate();
    const { user } = useSessionStore();
    const { openArtifactPanel } = useUIStore();

    const {
        messages,
        isStreaming,
        sendMessage,
        urgencyAssessment,
        clearUrgency,
        damageItems,
        clearDamage,
        events
    } = useChatStream(user?.id || 'demo_user_123');

    // Accessibility: Screen reader announcements for streaming
    useAIStreamingAccessibility(isStreaming, {
        onStreamStart: () => setAnnouncementMessage('AI is generating a response'),
        onStreamEnd: () => setAnnouncementMessage('AI response complete'),
    });

    // Keyboard shortcuts
    const shortcuts: AIKeyboardShortcut[] = [
        {
            key: '?',
            shiftKey: true,
            action: () => setShowShortcutsHelp(true),
            description: 'Show keyboard shortcuts',
        },
        {
            key: 'n',
            ctrlKey: true,
            action: () => {
                setInputMessage('');
                setSelectedImages([]);
            },
            description: 'Clear input',
        },
    ];
    useAIKeyboardShortcuts(shortcuts);

    // Extract thinking steps from events
    useEffect(() => {
        const thinkingEvents = events.filter(e => e.type === 'thinking');
        const steps: ThinkingStep[] = thinkingEvents.map((e, idx) => ({
            id: `step-${idx}`,
            step: e.content || 'Processing...',
            reasoning: e.details || '',
            confidence: e.confidence,
            timestamp: new Date().toISOString(),
        }));
        setThinkingSteps(steps);
    }, [events]);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!inputMessage.trim() && selectedImages.length === 0) return;

        setThinkingSteps([]);
        await sendMessage(inputMessage, selectedImages.length > 0 ? selectedImages : undefined);
        setInputMessage('');
        setSelectedImages([]);
    };

    const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files) {
            setSelectedImages(Array.from(e.target.files));
        }
    };

    const removeImage = (index: number) => {
        setSelectedImages(prev => prev.filter((_, i) => i !== index));
    };

    const handleRecommendationClick = (button: RecommendationButton) => {
        console.log('Recommendation clicked:', button);

        switch (button.action) {
            case 'route_to_studio':
                // Navigate to Transform Studio with context
                navigate('/studio', { state: { context: button.metadata } });
                break;

            case 'route_to_guide':
                // Navigate to DIY Guide with context
                navigate('/guide', { state: { context: button.metadata } });
                break;

            case 'show_cost_estimate':
            case 'show_materials':
            case 'show_building_codes':
            case 'show_cost_breakdown':
            case 'show_comparison':
            case 'show_suppliers':
            case 'show_safety':
            case 'show_tools':
                // Send a follow-up message to expand inline
                sendMessage(`Show me ${button.label.toLowerCase()}`);
                break;

            case 'regenerate_image':
                // Send a new image generation request
                if (button.metadata?.original_prompt) {
                    sendMessage(`Generate a different style: ${button.metadata.original_prompt}`);
                }
                break;

            case 'prompt_image_upload':
                // Trigger file input
                fileInputRef.current?.click();
                break;

            case 'prompt_alternatives':
                // Ask for product alternatives
                sendMessage('Find me alternative products with similar features');
                break;

            case 'prompt_installation':
                // Ask for installation guide
                sendMessage('How do I install this product?');
                break;

            case 'prompt_quantity':
                // Ask for quantity calculation
                sendMessage('How much of this product do I need for my project?');
                break;

            case 'prompt_timestamp':
                // Ask about a specific timestamp in the video
                sendMessage('What happens at 3:45 in the video?');
                break;

            case 'prompt_shopping_list':
                // Generate shopping list from video materials
                sendMessage('Generate a complete shopping list with prices for all materials in the video');
                break;

            case 'prompt_project_estimate':
                // Customize project estimate for user's space
                sendMessage('How much would this project cost for my space?');
                break;

            case 'prompt_better_fit':
                // Find products that fit better
                sendMessage('Find me products that would fit better in my space');
                break;

            case 'prompt_measurement':
                // Measurement guide
                sendMessage('How do I measure my space accurately for this product?');
                break;

            case 'prompt_contractors':
                // Find contractors
                sendMessage('Help me find qualified contractors for this repair');
                break;

            case 'prompt_cost_breakdown':
                // Detailed cost breakdown
                sendMessage('Give me a detailed cost breakdown for professional repair');
                break;

            case 'prompt_emergency':
                // Emergency steps
                sendMessage('What should I do right now to prevent further damage?');
                break;

            case 'prompt_video_tutorial':
                // Find video tutorials
                sendMessage('Find me YouTube tutorials for this repair');
                break;

            case 'prompt_safety':
                // Safety checklist
                sendMessage('Give me a complete safety checklist for this repair');
                break;

            // Contractor verification actions
            case 'prompt_final_checklist':
                sendMessage('Give me a final inspection checklist before I pay the contractor');
                break;

            case 'prompt_warranty':
                sendMessage('What warranty information should I get from the contractor in writing?');
                break;

            case 'prompt_correction_template':
                sendMessage('Help me write a professional request for corrections to the contractor');
                break;

            case 'prompt_payment_rights':
                sendMessage('What are my rights regarding withholding payment for incomplete or poor work?');
                break;

            case 'prompt_find_inspector':
                sendMessage('Help me find a qualified home inspector to verify this work');
                break;

            case 'prompt_second_opinion':
                sendMessage('How do I get a second opinion from another contractor?');
                break;

            case 'prompt_legal_advice':
                sendMessage('What are my legal options if the contractor refuses to fix the issues?');
                break;

            // Warranty lookup actions
            case 'prompt_find_parts':
                sendMessage('Where can I find genuine replacement parts for this model?');
                break;

            case 'prompt_register':
                sendMessage('How do I register this product for warranty coverage?');
                break;

            case 'prompt_support':
                sendMessage('How do I contact manufacturer customer support?');
                break;

            case 'prompt_recall':
                sendMessage('Are there any safety recalls for this model?');
                break;

            // Material calculation actions
            case 'prompt_find_products':
                sendMessage('Where can I buy these materials? Show me product options.');
                break;

            // Building code & permit actions
            case 'prompt_find_contractor':
                sendMessage('Help me find a licensed contractor for this work');
                break;

            case 'prompt_permit_application':
                sendMessage('Walk me through the permit application process step by step');
                break;

            case 'prompt_code_details':
                sendMessage('Show me the specific code requirements I need to follow');
                break;

            case 'prompt_inspection_prep':
                sendMessage('How do I prepare for building inspections?');
                break;

            // Before/after comparison actions
            case 'prompt_next_steps':
                sendMessage('What should I do next to complete this transformation?');
                break;

            case 'prompt_cost_analysis':
                sendMessage('Give me a detailed cost vs value analysis for this project');
                break;

            case 'prompt_share_tips':
                sendMessage('How can I best showcase this transformation? Tips for photos and sharing');
                break;

            case 'prompt_similar_projects':
                sendMessage('Show me similar transformation projects I could do in other areas');
                break;

            // Product comparison actions
            case 'prompt_find_deals':
                sendMessage('Where can I find the best deals on these products?');
                break;

            case 'prompt_detailed_specs':
                sendMessage('Show me a detailed specifications comparison');
                break;

            case 'prompt_user_reviews':
                sendMessage('What are users saying about these products? Show me reviews');
                break;

            case 'prompt_installation_comparison':
                sendMessage('Compare the installation difficulty and requirements');
                break;

            case 'continue_chat':
                // Just focus the input
                document.querySelector<HTMLTextAreaElement>('textarea')?.focus();
                break;

            default:
                console.warn('Unknown action:', button.action);
        }
    };

    const suggestionCards = [
        {
            icon: <AlertTriangle className="w-5 h-5" />,
            title: "Assess Urgency",
            description: "Is my issue an emergency?",
            prompt: "I have water leaking from my ceiling. Is this an emergency?",
            gradient: "from-red-500 to-orange-500"
        },
        {
            icon: <Hammer className="w-5 h-5" />,
            title: "DIY Feasibility",
            description: "Can I do this myself?",
            prompt: "Can I install a new kitchen faucet myself?",
            gradient: "from-blue-500 to-cyan-500"
        },
        {
            icon: <DollarSign className="w-5 h-5" />,
            title: "Cost Estimate",
            description: "What will this cost?",
            prompt: "How much does it cost to replace hardwood flooring?",
            gradient: "from-green-500 to-emerald-500"
        },
        {
            icon: <Sparkles className="w-5 h-5" />,
            title: "Design Ideas",
            description: "Get inspiration",
            prompt: "Show me modern kitchen design ideas",
            gradient: "from-purple-500 to-pink-500"
        }
    ];

    const getUrgencyColor = (level: string) => {
        const colors = {
            'IMMEDIATE': 'from-red-500 to-red-600',
            '24_HOURS': 'from-orange-500 to-orange-600',
            'THIS_WEEK': 'from-yellow-500 to-yellow-600',
            'PLANNING': 'from-blue-500 to-blue-600'
        };
        return colors[level as keyof typeof colors] || 'from-slate-500 to-slate-600';
    };

    // Right Panel Content
    const rightPanel = urgencyAssessment || damageItems.length > 0 ? (
        <div className="space-y-6">
            {/* Urgency Assessment */}
            {urgencyAssessment && (
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="space-y-3"
                >
                    <div className="flex items-center justify-between">
                        <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                            Urgency Assessment
                        </h3>
                        <button
                            onClick={clearUrgency}
                            className="text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-300"
                        >
                            Clear
                        </button>
                    </div>

                    <div className={`bg-gradient-to-r ${getUrgencyColor(urgencyAssessment.urgency_level)} 
                         text-white rounded-lg p-4`}>
                        <div className="text-lg font-bold mb-2">
                            {urgencyAssessment.urgency_level.replace('_', ' ')}
                        </div>
                        <p className="text-sm opacity-90">{urgencyAssessment.reasoning}</p>

                        {urgencyAssessment.immediate_action && (
                            <div className="mt-3 pt-3 border-t border-white/20">
                                <p className="text-xs font-medium mb-1">Immediate Action:</p>
                                <p className="text-sm">{urgencyAssessment.immediate_action}</p>
                            </div>
                        )}
                    </div>
                </motion.div>
            )}

            {/* Damage Items */}
            {damageItems.length > 0 && (
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="space-y-3"
                >
                    <div className="flex items-center justify-between">
                        <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                            Detected Issues
                        </h3>
                        <button
                            onClick={clearDamage}
                            className="text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-300"
                        >
                            Clear
                        </button>
                    </div>

                    <div className="space-y-2">
                        {damageItems.map((item, idx) => (
                            <div
                                key={idx}
                                className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 
                         rounded-lg p-3"
                            >
                                <div className="flex items-start justify-between mb-2">
                                    <span className="text-sm font-medium text-gray-900 dark:text-white">
                                        {item.category}
                                    </span>
                                    <span className={`
                    px-2 py-0.5 rounded text-xs font-medium
                    ${item.severity === 'critical' ? 'bg-red-100 text-red-700' : ''}
                    ${item.severity === 'high' ? 'bg-orange-100 text-orange-700' : ''}
                    ${item.severity === 'moderate' ? 'bg-yellow-100 text-yellow-700' : ''}
                    ${item.severity === 'low' ? 'bg-blue-100 text-blue-700' : ''}
                  `}>
                                        {item.severity}
                                    </span>
                                </div>
                                <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                                    {item.description}
                                </p>
                                <p className="text-xs text-gray-500 dark:text-gray-500">
                                    Location: {item.location} • {Math.round(item.confidence * 100)}% confident
                                </p>
                            </div>
                        ))}
                    </div>
                </motion.div>
            )}
        </div>
    ) : undefined;

    return (
        <AppShell rightPanel={rightPanel}>
            <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
                {/* Header */}
                <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
                                <Sparkles className="w-5 h-5 text-white" />
                            </div>
                            <div>
                                <div className="flex items-center gap-2">
                                    <h1 className="text-xl font-bold text-gray-900 dark:text-white">AI Chat Studio</h1>
                                    <AIBadge variant="subtle" />
                                </div>
                                <p className="text-sm text-gray-600 dark:text-gray-400">
                                    Ask anything about your home renovation
                                </p>
                            </div>
                        </div>

                        {/* Context Awareness Indicator */}
                        <div className="flex items-center gap-2 px-3 py-1.5 bg-purple-50 dark:bg-purple-900/20 rounded-full border border-purple-200 dark:border-purple-800">
                            <Sparkles className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                            <span className="text-xs font-medium text-purple-700 dark:text-purple-300">
                                Context: General Chat
                            </span>
                        </div>

                        {/* Streaming Indicator */}
                        {isStreaming && (
                            <AIStreamingIndicator variant="pulse" message="AI is thinking..." />
                        )}

                        {/* Keyboard Shortcuts Button */}
                        <button
                            onClick={() => setShowShortcutsHelp(true)}
                            className="text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
                            title="Keyboard shortcuts (Shift + ?)"
                        >
                            Press <kbd className="px-1.5 py-0.5 bg-gray-100 dark:bg-gray-800 rounded text-xs">?</kbd> for shortcuts
                        </button>
                    </div>
                </div>

                {/* Messages Area */}
                <div className="flex-1 overflow-y-auto px-6 py-6">
                    <motion.div
                        variants={staggerContainer}
                        initial="hidden"
                        animate="visible"
                        className="max-w-4xl mx-auto space-y-6"
                    >
                        {/* Welcome / Suggestions */}
                        {messages.length === 0 && !isStreaming && (
                            <div className="space-y-6">
                                <div className="text-center py-12">
                                    <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
                                        How can I help you today?
                                    </h2>
                                    <p className="text-gray-600 dark:text-gray-400">
                                        Get instant answers about repairs, renovations, and home improvement
                                    </p>
                                </div>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {suggestionCards.map((card, idx) => (
                                        <motion.button
                                            key={idx}
                                            variants={fadeInUp}
                                            onClick={() => setInputMessage(card.prompt)}
                                            className="group text-left p-5 bg-white dark:bg-gray-800 border border-gray-200 
                               dark:border-gray-700 rounded-xl hover:shadow-lg transition-all"
                                        >
                                            <div className={`inline-flex p-2 bg-gradient-to-br ${card.gradient} 
                                    rounded-lg text-white mb-3`}>
                                                {card.icon}
                                            </div>
                                            <h3 className="font-semibold text-gray-900 dark:text-white mb-1 
                                   group-hover:text-blue-600 dark:group-hover:text-blue-400 
                                   transition-colors">
                                                {card.title}
                                            </h3>
                                            <p className="text-sm text-gray-600 dark:text-gray-400">
                                                {card.description}
                                            </p>
                                        </motion.button>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Messages */}
                        {messages.map((msg) => (
                            <ChatMessage
                                key={msg.id}
                                {...msg}
                                sources={msg.sources || []}
                                onRecommendationClick={handleRecommendationClick}
                            />
                        ))}

                        {/* Thinking Process */}
                        {isStreaming && thinkingSteps.length > 0 && (
                            <ThinkingBubble
                                steps={thinkingSteps}
                                isActive={isStreaming}
                                variant="detailed"
                            />
                        )}

                        {/* Streaming Skeleton */}
                        {isStreaming && messages.length > 0 && thinkingSteps.length === 0 && (
                            <SkeletonChatMessage isUser={false} />
                        )}

                        <div ref={messagesEndRef} />
                    </motion.div>
                </div>

                {/* Input Area */}
                <div className="border-t border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
                    <div className="max-w-4xl mx-auto">
                        {/* Selected Images Preview */}
                        <AnimatePresence>
                            {selectedImages.length > 0 && (
                                <motion.div
                                    initial={{ opacity: 0, height: 0 }}
                                    animate={{ opacity: 1, height: 'auto' }}
                                    exit={{ opacity: 0, height: 0 }}
                                    className="mb-3 flex gap-2 overflow-x-auto pb-2"
                                >
                                    {selectedImages.map((img, idx) => (
                                        <div key={idx} className="relative flex-shrink-0">
                                            <img
                                                src={URL.createObjectURL(img)}
                                                alt={`Upload ${idx + 1}`}
                                                className="h-20 w-20 object-cover rounded-lg"
                                            />
                                            <button
                                                onClick={() => removeImage(idx)}
                                                className="absolute -top-2 -right-2 p-1 bg-red-500 text-white 
                                 rounded-full hover:bg-red-600 transition-colors"
                                            >
                                                <X className="w-3 h-3" />
                                            </button>
                                        </div>
                                    ))}
                                </motion.div>
                            )}
                        </AnimatePresence>

                        {/* Input Form */}
                        <form onSubmit={handleSubmit} className="flex gap-3">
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
                                className="p-3 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 
                         dark:hover:bg-gray-700 rounded-lg transition-colors"
                                disabled={isStreaming}
                            >
                                <Paperclip className="w-5 h-5 text-gray-600 dark:text-gray-400" />
                            </button>

                            <input
                                type="text"
                                value={inputMessage}
                                onChange={(e) => setInputMessage(e.target.value)}
                                placeholder="Ask me anything about your home..."
                                disabled={isStreaming}
                                className="flex-1 px-4 py-3 bg-gray-100 dark:bg-gray-800 border-0 rounded-lg
                         text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400
                         focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400 focus:outline-none
                         disabled:opacity-50"
                            />

                            <button
                                type="submit"
                                disabled={isStreaming || (!inputMessage.trim() && selectedImages.length === 0)}
                                className="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white 
                         rounded-lg font-medium hover:from-blue-700 hover:to-purple-700 
                         transition-all disabled:opacity-50 disabled:cursor-not-allowed
                         flex items-center gap-2"
                            >
                                <Send className="w-4 h-4" />
                                <span>Send</span>
                            </button>
                        </form>

                        <p className="text-xs text-gray-500 dark:text-gray-400 mt-2 text-center">
                            AI can make mistakes. Verify important information.
                        </p>
                    </div>
                </div>
            </div>

            {/* Accessibility: Live Region for Screen Reader Announcements */}
            <AILiveRegion message={announcementMessage} priority="polite" />

            {/* Keyboard Shortcuts Help Modal */}
            <AIKeyboardShortcutsHelp
                shortcuts={shortcuts}
                isOpen={showShortcutsHelp}
                onClose={() => setShowShortcutsHelp(false)}
            />
        </AppShell>
    );
};

// Wrap with ErrorBoundary for production error handling
export const ChatStudioPage: React.FC = () => (
    <ErrorBoundary showDetails={import.meta.env.DEV}>
        <ChatStudioPageContent />
    </ErrorBoundary>
);
