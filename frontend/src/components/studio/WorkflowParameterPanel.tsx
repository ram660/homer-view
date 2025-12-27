/**
 * WorkflowParameterPanel - Dynamic parameter inputs for workflows
 * 
 * Renders workflow-specific parameter forms:
 * - Virtual Staging: style, room_type
 * - Material Swap: surface, new_material
 * - Sky Colors: sky_mood
 * - Shop the Look: product_urls
 * - Compare Products: product_urls
 */

import React from 'react';
import { StudioWorkflow } from './WorkflowSelector';

interface WorkflowParameterPanelProps {
    workflow: StudioWorkflow;
    params: Record<string, any>;
    onParamsChange: (params: Record<string, any>) => void;
    disabled?: boolean;
}

export const WorkflowParameterPanel: React.FC<WorkflowParameterPanelProps> = ({
    workflow,
    params,
    onParamsChange,
    disabled = false,
}) => {
    const updateParam = (key: string, value: any) => {
        onParamsChange({ ...params, [key]: value });
    };

    // Virtual Staging Parameters
    if (workflow.id === 'virtual-staging') {
        return (
            <div className="space-y-4">
                <div>
                    <label htmlFor="staging-style" className="block text-sm font-medium text-gray-700 mb-2">
                        Staging Style
                    </label>
                    <select
                        id="staging-style"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={params.style || 'modern'}
                        onChange={(e) => updateParam('style', e.target.value)}
                        disabled={disabled}
                        aria-label="Select staging style"
                    >
                        <option value="modern">Modern</option>
                        <option value="cozy">Cozy</option>
                        <option value="budget">Budget-Friendly</option>
                        <option value="luxury">Luxury</option>
                        <option value="minimalist">Minimalist</option>
                    </select>
                </div>

                <div>
                    <label htmlFor="room-type" className="block text-sm font-medium text-gray-700 mb-2">
                        Room Type
                    </label>
                    <select
                        id="room-type"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={params.room_type || 'living_room'}
                        onChange={(e) => updateParam('room_type', e.target.value)}
                        disabled={disabled}
                        aria-label="Select room type"
                    >
                        <option value="living_room">Living Room</option>
                        <option value="bedroom">Bedroom</option>
                        <option value="kitchen">Kitchen</option>
                        <option value="bathroom">Bathroom</option>
                        <option value="office">Home Office</option>
                    </select>
                </div>
            </div>
        );
    }

    // Material Swap Parameters
    if (workflow.id === 'material-swap') {
        return (
            <div className="space-y-4">
                <div>
                    <label htmlFor="surface-type" className="block text-sm font-medium text-gray-700 mb-2">
                        Surface Type
                    </label>
                    <select
                        id="surface-type"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={params.surface || 'walls'}
                        onChange={(e) => updateParam('surface', e.target.value)}
                        disabled={disabled}
                        aria-label="Select surface type"
                    >
                        <option value="walls">Walls</option>
                        <option value="flooring">Flooring</option>
                        <option value="countertops">Countertops</option>
                        <option value="cabinets">Cabinets</option>
                    </select>
                </div>

                <div>
                    <label htmlFor="new-material" className="block text-sm font-medium text-gray-700 mb-2">
                        New Material
                    </label>
                    <input
                        id="new-material"
                        type="text"
                        placeholder="e.g., white subway tiles, hardwood oak, marble"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={params.new_material || ''}
                        onChange={(e) => updateParam('new_material', e.target.value)}
                        disabled={disabled}
                        aria-label="Enter new material"
                    />
                </div>
            </div>
        );
    }

    // Sky Colors Parameters
    if (workflow.id === 'sky-colors') {
        return (
            <div className="space-y-4">
                <div>
                    <label htmlFor="sky-mood" className="block text-sm font-medium text-gray-700 mb-2">
                        Sky Mood
                    </label>
                    <select
                        id="sky-mood"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={params.sky_mood || 'sunset'}
                        onChange={(e) => updateParam('sky_mood', e.target.value)}
                        disabled={disabled}
                        aria-label="Select sky mood"
                    >
                        <option value="sunset">Golden Sunset</option>
                        <option value="blue_hour">Blue Hour</option>
                        <option value="stormy">Dramatic Storm</option>
                        <option value="clear">Clear Blue Sky</option>
                        <option value="overcast">Soft Overcast</option>
                    </select>
                </div>
            </div>
        );
    }

    // Shop the Look / Compare Products - Product URLs
    if (workflow.id === 'shop-the-look' || workflow.id === 'compare-products') {
        const urls = params.product_urls || ['', '', ''];

        return (
            <div className="space-y-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                    Product URLs (up to 3)
                </label>
                {urls.map((url: string, index: number) => (
                    <input
                        key={index}
                        id={`product-url-${index}`}
                        type="url"
                        placeholder={`Product URL ${index + 1}`}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        value={url}
                        onChange={(e) => {
                            const newUrls = [...urls];
                            newUrls[index] = e.target.value;
                            updateParam('product_urls', newUrls);
                        }}
                        disabled={disabled}
                        aria-label={`Product URL ${index + 1}`}
                    />
                ))}
            </div>
        );
    }

    return null;
};

