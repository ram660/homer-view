"""
Script to inject chat service helper methods into the ChatService class.

This script safely adds the workflow integration helper methods to chat_service.py
by inserting them before the global service instance declaration.
"""

import re

# Read the helper methods
with open('backend/services/chat_service_helpers.py', 'r', encoding='utf-8') as f:
    helper_content = f.read()

# Extract just the method definitions (skip the docstring at top)
lines = helper_content.split('\n')
method_start_index = None
for i, line in enumerate(lines):
    if line.strip().startswith('async def _invoke_workflow_from_chat'):
        method_start_index = i
        break

if method_start_index is None:
    print("❌ Could not find method definitions in helper file")
    exit(1)

# Get just the methods (with proper indentation)
helper_methods = '\n'.join(lines[method_start_index:])

# Read the main chat service file
with open('backend/services/chat_service.py', 'r', encoding='utf-8') as f:
    chat_service_content = f.read()

# Find the line with "# Global service instance"
insertion_marker = "# Global service instance"
insertion_index = chat_service_content.find(insertion_marker)

if insertion_index == -1:
    print("❌ Could not find insertion point in chat_service.py")
    exit(1)

# Insert the helper methods before the global service instance
new_content = (
    chat_service_content[:insertion_index] +
    "\n    # 🔥 PHASE 7: Workflow Integration Helper Methods\n" +
    helper_methods +
    "\n\n" +
    chat_service_content[insertion_index:]
)

# Write the updated content
with open('backend/services/chat_service.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Successfully injected helper methods into chat_service.py")
print(f"Added {len(helper_methods.split('def '))-1} helper methods")
