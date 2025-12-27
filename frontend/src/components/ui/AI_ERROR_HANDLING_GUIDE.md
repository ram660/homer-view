# AI Error Handling Guide

## Overview

This guide covers error handling components and utilities for AI-specific failures. These components provide graceful degradation, automatic retry logic, and user-friendly error messages.

---

## Components

### AIErrorAlert

Displays user-friendly error messages for AI failures with retry options.

```tsx
import { AIErrorAlert, type AIError } from '../ui';

const error: AIError = {
  type: 'timeout',
  message: 'Request timed out',
  details: 'Connection timeout after 30 seconds',
  retryable: true,
  suggestedAction: 'Try again with a simpler request'
};

<AIErrorAlert
  error={error}
  onRetry={() => retryRequest()}
  onDismiss={() => clearError()}
  showDetails={import.meta.env.DEV}
/>
```

**Error Types:**
- `timeout` - Request took too long (yellow)
- `rate_limit` - Too many requests (yellow)
- `model_overload` - AI service busy (yellow)
- `invalid_input` - Bad user input (orange)
- `content_filter` - Content blocked (orange)
- `network` - Connection issue (red)
- `server` - Server error (red)
- `unknown` - Unknown error (red)

**Features:**
- Color-coded by severity
- User-friendly messages
- Expandable technical details
- Retry button (if retryable)
- Suggested actions

---

### useAIRetry Hook

Automatic retry logic with exponential backoff.

```tsx
import { useAIRetry } from '../ui';
import { toAIError } from '../utils/aiErrorUtils';

function MyComponent() {
  const { retryState, executeWithRetry } = useAIRetry({
    maxAttempts: 3,
    delayMs: 2000,
    backoffMultiplier: 2,
    onRetry: (attempt) => console.log(`Retry attempt ${attempt}`)
  });

  const handleGenerate = async () => {
    const result = await executeWithRetry(
      async () => {
        const response = await fetch('/api/generate');
        if (!response.ok) throw await toAIError(response);
        return response.json();
      },
      (error) => {
        console.error('All retries failed:', error);
      }
    );

    if (result) {
      // Success!
    }
  };

  return (
    <div>
      <button onClick={handleGenerate} disabled={retryState.isRetrying}>
        Generate
      </button>
      
      {retryState.isRetrying && (
        <p>Retrying... (Attempt {retryState.attempt})</p>
      )}
      
      {retryState.nextRetryIn && (
        <p>Next retry in {retryState.nextRetryIn}ms</p>
      )}
    </div>
  );
}
```

**Config Options:**
- `maxAttempts` (default: 3) - Maximum retry attempts
- `delayMs` (default: 2000) - Initial delay between retries
- `backoffMultiplier` (default: 2) - Exponential backoff multiplier
- `onRetry` - Callback on each retry

**Retry Schedule:**
- Attempt 1: Immediate
- Attempt 2: 2 seconds delay
- Attempt 3: 4 seconds delay
- Attempt 4: 8 seconds delay (if maxAttempts = 4)

---

### AITimeout

Wrapper component with timeout handling.

```tsx
import { AITimeout, AIFallback } from '../ui';

<AITimeout
  timeoutMs={30000}
  onTimeout={() => console.log('Timed out!')}
  fallback={
    <AIFallback
      title="Request Timed Out"
      message="The AI is taking longer than expected"
      action={{
        label: 'Try Again',
        onClick: () => retry()
      }}
    />
  }
>
  <AIGeneratingContent />
</AITimeout>
```

---

### AIFallback

Fallback UI when AI service is unavailable.

```tsx
import { AIFallback } from '../ui';

<AIFallback
  title="AI Service Unavailable"
  message="We're having trouble connecting. You can still use basic features."
  action={{
    label: 'Use Basic Mode',
    onClick: () => switchToBasicMode()
  }}
/>
```

---

## Utilities

### toAIError

Convert any error to AIError format.

```tsx
import { toAIError } from '../utils/aiErrorUtils';

try {
  const response = await fetch('/api/generate');
  if (!response.ok) {
    const aiError = await toAIError(response);
    setError(aiError);
  }
} catch (err) {
  const aiError = await toAIError(err);
  setError(aiError);
}
```

### parseHTTPError

Parse HTTP response to AIError.

```tsx
import { parseHTTPError } from '../utils/aiErrorUtils';

const response = await fetch('/api/generate');
if (!response.ok) {
  const error = await parseHTTPError(response);
  // error.type will be 'timeout', 'rate_limit', etc.
}
```

### getRetryDelay

Get appropriate retry delay for error type.

```tsx
import { getRetryDelay } from '../utils/aiErrorUtils';

const delay = getRetryDelay('rate_limit', 2); // 120000ms (2 minutes)
```

---

## Complete Example

```tsx
import { useState } from 'react';
import { AIErrorAlert, useAIRetry, AIThinking } from '../ui';
import { toAIError, type AIError } from '../utils/aiErrorUtils';

function AIGeneratorComponent() {
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<AIError | null>(null);
  const [result, setResult] = useState<string | null>(null);

  const { retryState, executeWithRetry } = useAIRetry({
    maxAttempts: 3,
    delayMs: 2000,
  });

  const handleGenerate = async () => {
    setIsGenerating(true);
    setError(null);

    const data = await executeWithRetry(
      async () => {
        const response = await fetch('/api/ai/generate', {
          method: 'POST',
          body: JSON.stringify({ prompt: 'Generate content' }),
        });

        if (!response.ok) {
          throw await toAIError(response);
        }

        return response.json();
      },
      (err) => setError(err)
    );

    if (data) {
      setResult(data.content);
    }

    setIsGenerating(false);
  };

  return (
    <div>
      <button onClick={handleGenerate} disabled={isGenerating}>
        Generate with AI
      </button>

      {isGenerating && (
        <AIThinking
          message="Generating content..."
          phase={retryState.isRetrying ? `Retry ${retryState.attempt}` : undefined}
        />
      )}

      {error && (
        <AIErrorAlert
          error={error}
          onRetry={handleGenerate}
          onDismiss={() => setError(null)}
          showDetails={import.meta.env.DEV}
        />
      )}

      {result && <div>{result}</div>}
    </div>
  );
}
```

---

## Best Practices

1. **Always use toAIError()** to convert errors for consistent handling
2. **Show retry buttons** for retryable errors (timeout, rate_limit, etc.)
3. **Use exponential backoff** to avoid overwhelming the server
4. **Provide fallback content** when AI is unavailable
5. **Show technical details** only in development mode
6. **Give suggested actions** to help users resolve issues
7. **Track retry attempts** to prevent infinite loops

---

## Accessibility

- Error alerts use appropriate ARIA roles
- Retry buttons are keyboard accessible
- Error messages are screen reader friendly
- Color is not the only indicator (icons + text)

