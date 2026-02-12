import asyncio
from pr_tracker import GitHubTracker

async def test():
    async with GitHubTracker() as tracker:
        # Fetch repos
        repos = await tracker.fetch_user_repos()
        print(f"\n✅ Found {len(repos)} repositories:\n")
        
        for repo in repos[:5]:  # Show first 5
            print(f"  - {repo['name']} ({repo['full_name']})")
        
        # Generate report
        print("\n" + "="*60)
        print("PR REPORT")
        print("="*60 + "\n")
        report = await tracker.generate_report()
        print(report)

if __name__ == "__main__":
    asyncio.run(test())
