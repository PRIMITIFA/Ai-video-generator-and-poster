#!/usr/bin/env python3
"""
Quick video generator - Fastest way to generate videos
Single command to create a video without interactive menu
"""

import sys
import argparse
from playertradehub_auto_poster import PlayerTradeHubSystem, PLAYERTRADEHUB_PROMPTS

def main():
    parser = argparse.ArgumentParser(
        description="Quick video generator for PlayerTradeHub"
    )
    parser.add_argument(
        "--prompt",
        type=int,
        required=True,
        help="Prompt ID (1-10)"
    )
    parser.add_argument(
        "--quality",
        choices=["fast", "balanced", "quality"],
        default="balanced",
        help="Video quality (default: balanced)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available prompts"
    )

    args = parser.parse_args()

    if args.list:
        print("\nAvailable Prompts:")
        print("=" * 60)
        for i, prompt in enumerate(PLAYERTRADEHUB_PROMPTS, 1):
            print(f"{i:2d}. {prompt['title']:<40} ({prompt['expected_views']})")
        print("=" * 60)
        return

    if not 1 <= args.prompt <= 10:
        print(f"Error: Prompt ID must be 1-10")
        sys.exit(1)

    system = PlayerTradeHubSystem()
    video_path = system.generate_single_video(args.prompt, args.quality)

    if video_path:
        print(f"\n✓ Video generated: {video_path}")
        sys.exit(0)
    else:
        print(f"\n✗ Video generation failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
