/**
 * useURLDetection Hook
 * Detects URLs in text input
 */

import { useEffect, useState } from 'react';

export function useURLDetection(text: string) {
    const [urls, setUrls] = useState<string[]>([]);

    useEffect(() => {
        // URL regex pattern
        const urlPattern = /(https?:\/\/[^\s]+)/g;
        const matches = text.match(urlPattern);
        
        if (matches) {
            setUrls(matches);
        } else {
            setUrls([]);
        }
    }, [text]);

    return urls;
}
