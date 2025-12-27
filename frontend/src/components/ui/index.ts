/**
 * UI Components - Barrel Export
 * Central export for all reusable UI components
 */

// ============================================
// PHASE 1 - FOUNDATION COMPONENTS
// ============================================

export { ThinkingBubble } from './ThinkingBubble';
export type { ThinkingBubbleProps, ThinkingStep } from './ThinkingBubble';

export { ProgressTimeline } from './ProgressTimeline';
export type { ProgressTimelineProps, TimelineStep } from './ProgressTimeline';

export {
    Skeleton,
    SkeletonText,
    SkeletonCard,
    SkeletonImage,
    SkeletonChatMessage,
    SkeletonAnalysisPanel
} from './SkeletonLoader';

export { StreamingText, StreamingMarkdown } from './StreamingText';
export type { StreamingTextProps, StreamingMarkdownProps } from './StreamingText';

export { ArtifactPanel } from './ArtifactPanel';
export type { ArtifactPanelProps, Artifact, ArtifactType } from './ArtifactPanel';

// ============================================
// PHASE 2 - AI CHAT STUDIO COMPONENTS
// ============================================

export { SourceCitation, CitationList } from './SourceCitation';
export type { SourceCitationProps, CitationListProps, Source, SourceType } from './SourceCitation';

export { ChatMessage } from './ChatMessage';
export type { ChatMessageProps, Message } from './ChatMessage';

// ============================================
// PHASE 3 - TRANSFORM STUDIO COMPONENTS
// ============================================

export { ComprehensiveAnalysisViewer } from '../analysis/ComprehensiveAnalysisViewer';
export type {
    ComprehensiveAnalysis,
    SceneAnalysis,
    DimensionAnalysis,
    ObjectAnalysis,
    MaterialAnalysis as AnalysisMaterial,
    ColorAnalysis,
    HazardAnalysis,
    OpportunityAnalysis
} from '../analysis/ComprehensiveAnalysisViewer';

export { BeforeAfterComparison } from '../transform/BeforeAfterComparison';
export type { ComparisonMode } from '../transform/BeforeAfterComparison';

export { MaterialEditor } from '../transform/MaterialEditor';
export type { Material, MaterialAlternative } from '../transform/MaterialEditor';

// ============================================
// PHASE 2 - AI-SPECIFIC DESIGN PRINCIPLES
// ============================================

// AI Transparency & Confidence Indicators
export { AIConfidence, AIBadge, AIThinking } from './AIIndicators';
export type { AIConfidenceProps, AIBadgeProps, AIThinkingProps } from './AIIndicators';

// AI Explainability Components
export { AIReasoning, AIDataSources } from './AIExplainability';
export type { AIReasoningProps, AIDataSourcesProps, ReasoningStep, DataSource } from './AIExplainability';

// AI Error Handling & Recovery
export { AIErrorAlert, useAIRetry, AITimeout, AIFallback } from './AIErrorHandling';
export type {
    AIErrorAlertProps,
    AIError,
    AIErrorType,
    RetryConfig,
    RetryState,
    AITimeoutProps,
    AIFallbackProps
} from './AIErrorHandling';

// AI Progress & Streaming Indicators
export {
    AIPhaseProgress,
    AIProgressBar,
    AIStreamingIndicator,
    AIGenerationStats
} from './AIProgress';
export type {
    AIPhaseProgressProps,
    AIPhase,
    AIProgressBarProps,
    AIStreamingIndicatorProps,
    AIGenerationStatsProps
} from './AIProgress';

// AI User Control & Customization
export {
    AIFeedback,
    AIRegenerate,
    AICopyButton,
    AIEditMode,
    AIActionMenu
} from './AIUserControl';
export type {
    AIFeedbackProps,
    FeedbackType,
    AIRegenerateProps,
    AICopyButtonProps,
    AIEditModeProps,
    AIActionMenuProps,
    AIAction
} from './AIUserControl';

// AI Response Card (Comprehensive Component)
export { AIResponseCard } from './AIResponseCard';
export type { AIResponseCardProps } from './AIResponseCard';

// AI Trust & Safety
export {
    AISourceCitation,
    AISafetyWarning,
    AIVerificationBadge
} from './AITrustSafety';
export type {
    AISourceCitationProps,
    Source,
    AISafetyWarningProps,
    SafetyLevel,
    AIVerificationBadgeProps,
    VerificationStatus
} from './AITrustSafety';

// AI Accessibility
export {
    AILiveRegion,
    AIKeyboardShortcutsHelp,
    AISkipLink
} from './AIAccessibility';
export type {
    AILiveRegionProps,
    AIKeyboardShortcutsHelpProps,
    AISkipLinkProps
} from './AIAccessibility';
