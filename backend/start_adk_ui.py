"""
Start ADK Development UI for testing the streaming chat agent.

This script launches the ADK web UI to test multi-modal streaming chat scenarios.
"""

import sys
import os
import subprocess

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Launch ADK web UI for the root agent."""
    
    # Path to the root agent file
    agent_file = "adk_agents/root_agent.py"
    
    print("=" * 80)
    print("🚀 Starting ADK Development UI")
    print("=" * 80)
    print(f"\n📁 Agent file: {agent_file}")
    print("\n📝 This will launch the ADK web interface for testing:")
    print("   - Streaming text-only queries")
    print("   - Multi-turn conversations with context")
    print("   - Multi-modal queries (image + text)")
    print("   - Follow-up questions with image context")
    print("\n" + "=" * 80)
    
    # Try different methods to run ADK
    methods = [
        # Method 1: Direct adk command (if in PATH)
        ["adk", "web", agent_file],
        
        # Method 2: Python module
        ["python", "-m", "google.adk.cli", "web", agent_file],
        
        # Method 3: Full path to adk.exe (Windows)
        [r"C:\Users\ramma\AppData\Local\Programs\Python\Python311\Scripts\adk.exe", "web", agent_file],
    ]
    
    for i, cmd in enumerate(methods, 1):
        print(f"\n🔄 Attempt {i}: {' '.join(cmd)}")
        try:
            # Run the command
            result = subprocess.run(cmd, check=True)
            print(f"\n✅ ADK UI launched successfully!")
            return result.returncode
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"❌ Method {i} failed: {e}")
            if i < len(methods):
                print(f"   Trying next method...")
            continue
    
    # If all methods failed
    print("\n" + "=" * 80)
    print("❌ ERROR: Could not launch ADK UI")
    print("=" * 80)
    print("\n💡 Please try manually:")
    print(f"   1. Open terminal in: {os.getcwd()}")
    print(f"   2. Run: adk web {agent_file}")
    print("\n📚 If 'adk' command not found, install with:")
    print("   pip install --upgrade google-adk")
    print("\n" + "=" * 80)
    return 1

if __name__ == "__main__":
    sys.exit(main())

