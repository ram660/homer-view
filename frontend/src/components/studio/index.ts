/**
 * Studio Components - Barrel Export
 *
 * Reusable components for Transform Studio page
 */

export { WorkflowSelector } from './WorkflowSelector';
export { ImageUploadZone } from './ImageUploadZone';
export { WorkflowParameterPanel } from './WorkflowParameterPanel';
export { ResultsDisplay } from './ResultsDisplay';

// Skeleton Loaders
export {
    WorkflowSelectorSkeleton,
    ImageUploadZoneSkeleton,
    WorkflowParameterPanelSkeleton,
    ResultsDisplaySkeleton,
    StudioPageSkeleton,
} from './StudioSkeletons';

export type { StudioWorkflow } from './WorkflowSelector';

// Modern studio components
export { CanvasControl } from './CanvasControl';
export { TransformCanvas } from './TransformCanvas';
export { InsightsPanel } from './InsightsPanel';
