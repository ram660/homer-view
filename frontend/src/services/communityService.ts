/**
 * Community Sharing Service
 * 
 * Handles sharing transformations to the community feed
 */

interface ShareToCommunityCommunityData {
    projectName: string;
    description?: string;
    roomType: string;
    style: string;
    originalImage: string;
    transformedImage: string;
    tags?: string[];
    isPublic?: boolean;
    allowComments?: boolean;
    showCost?: boolean;
    totalCost?: number;
}

interface CommunityPost {
    id: string;
    userId: string;
    projectName: string;
    description: string;
    roomType: string;
    style: string;
    originalImage: string;
    transformedImage: string;
    tags: string[];
    isPublic: boolean;
    allowComments: boolean;
    showCost: boolean;
    totalCost?: number;
    likesCount: number;
    commentsCount: number;
    viewsCount: number;
    createdAt: string;
    updatedAt: string;
}

interface ShareResult {
    success: boolean;
    postId?: string;
    url?: string;
    error?: string;
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Share transformation to community feed
 */
export async function shareToCommunity(
    data: ShareToCommunityCommunityData
): Promise<ShareResult> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/share`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                project_name: data.projectName,
                description: data.description || '',
                room_type: data.roomType,
                style: data.style,
                original_image: data.originalImage,
                transformed_image: data.transformedImage,
                tags: data.tags || [],
                is_public: data.isPublic !== false,
                allow_comments: data.allowComments !== false,
                show_cost: data.showCost || false,
                total_cost: data.totalCost
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to share to community');
        }

        const result = await response.json();

        return {
            success: true,
            postId: result.post_id,
            url: `${window.location.origin}/community/post/${result.post_id}`
        };
    } catch (error) {
        console.error('Failed to share to community:', error);
        return {
            success: false,
            error: error instanceof Error ? error.message : 'Unknown error'
        };
    }
}

/**
 * Share via native Web Share API (mobile/modern browsers)
 */
export async function shareViaWebShare(data: {
    title: string;
    text: string;
    url?: string;
    image?: string;
}): Promise<boolean> {
    if (!navigator.share) {
        console.warn('Web Share API not supported');
        return false;
    }

    try {
        const shareData: ShareData = {
            title: data.title,
            text: data.text,
            url: data.url
        };

        // If image is provided and File API is supported
        if (data.image && navigator.canShare) {
            // Convert data URL to blob
            const blob = await fetch(data.image).then(r => r.blob());
            const file = new File([blob], 'transformation.jpg', { type: 'image/jpeg' });

            // Check if files can be shared
            if (navigator.canShare({ files: [file] })) {
                shareData.files = [file];
            }
        }

        await navigator.share(shareData);
        return true;
    } catch (error) {
        if ((error as Error).name === 'AbortError') {
            // User cancelled share - not an error
            return false;
        }
        console.error('Share failed:', error);
        return false;
    }
}

/**
 * Copy share link to clipboard
 */
export async function copyShareLink(postId: string): Promise<boolean> {
    const url = `${window.location.origin}/community/post/${postId}`;

    try {
        await navigator.clipboard.writeText(url);
        return true;
    } catch (error) {
        console.error('Failed to copy link:', error);

        // Fallback for older browsers
        try {
            const textArea = document.createElement('textarea');
            textArea.value = url;
            textArea.style.position = 'fixed';
            textArea.style.left = '-9999px';
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            return true;
        } catch (fallbackError) {
            console.error('Fallback copy failed:', fallbackError);
            return false;
        }
    }
}

/**
 * Share to social media platforms
 */
export function shareToSocialMedia(platform: 'facebook' | 'twitter' | 'pinterest' | 'linkedin', data: {
    url: string;
    title: string;
    description?: string;
    image?: string;
}): void {
    const encodedUrl = encodeURIComponent(data.url);
    const encodedTitle = encodeURIComponent(data.title);
    const encodedDescription = encodeURIComponent(data.description || '');
    const encodedImage = encodeURIComponent(data.image || '');

    let shareUrl = '';

    switch (platform) {
        case 'facebook':
            shareUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodedUrl}`;
            break;

        case 'twitter':
            shareUrl = `https://twitter.com/intent/tweet?url=${encodedUrl}&text=${encodedTitle}`;
            break;

        case 'pinterest':
            shareUrl = `https://pinterest.com/pin/create/button/?url=${encodedUrl}&media=${encodedImage}&description=${encodedTitle}`;
            break;

        case 'linkedin':
            shareUrl = `https://www.linkedin.com/sharing/share-offsite/?url=${encodedUrl}`;
            break;
    }

    if (shareUrl) {
        window.open(shareUrl, '_blank', 'width=600,height=600');
    }
}

/**
 * Get community post by ID
 */
export async function getCommunityPost(postId: string): Promise<CommunityPost | null> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}`);

        if (!response.ok) {
            throw new Error('Post not found');
        }

        return await response.json();
    } catch (error) {
        console.error('Failed to fetch post:', error);
        return null;
    }
}

/**
 * Like a community post
 */
export async function likePost(postId: string): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}/like`, {
            method: 'POST'
        });

        return response.ok;
    } catch (error) {
        console.error('Failed to like post:', error);
        return false;
    }
}

/**
 * Unlike a community post
 */
export async function unlikePost(postId: string): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}/like`, {
            method: 'DELETE'
        });

        return response.ok;
    } catch (error) {
        console.error('Failed to unlike post:', error);
        return false;
    }
}

/**
 * Add comment to a post
 */
export async function addComment(postId: string, comment: string): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}/comments`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ comment })
        });

        return response.ok;
    } catch (error) {
        console.error('Failed to add comment:', error);
        return false;
    }
}

/**
 * Report inappropriate content
 */
export async function reportPost(
    postId: string,
    reason: 'spam' | 'inappropriate' | 'copyright' | 'other',
    details?: string
): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}/report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ reason, details })
        });

        return response.ok;
    } catch (error) {
        console.error('Failed to report post:', error);
        return false;
    }
}

/**
 * Delete user's own post
 */
export async function deletePost(postId: string): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/api/v1/community/posts/${postId}`, {
            method: 'DELETE'
        });

        return response.ok;
    } catch (error) {
        console.error('Failed to delete post:', error);
        return false;
    }
}
