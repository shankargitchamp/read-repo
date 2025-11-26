# agents/pr_recommendation_agent.py
from services.observability import get_logger
import os

logger = get_logger('pr_recommender')

class PRRecommendationAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        broker.subscribe('issues.fetched', self.on_issues)
        broker.subscribe('pr.candidates', self.on_pr_candidates)

    async def on_issues(self, message):
        # when issues are fetched, look for candidate PRs (mocked)
        repo = message['repo']
        # for demo: publish pr candidates and include patch file paths located under <repo>/prs/
        def pick_patch(name):
            ppatch = os.path.join(repo, 'prs', f'{name}.patch')
            pdiff = os.path.join(repo, 'prs', f'{name}.diff')
            return pdiff if os.path.exists(pdiff) else ppatch

        candidates = [
            {'id': 'pr12', 'title': 'fix memory via free', 'diff': '...', 'patch_file': pick_patch('pr12')},
            {'id': 'pr15', 'title': 'refactor parser', 'diff': '...', 'patch_file': pick_patch('pr15')},
            {'id': 'pr18', 'title': 'attempted fix (unsafe)', 'diff': '...', 'patch_file': pick_patch('pr18')},
        ]
        await self.broker.publish('pr.candidates', {'repo': repo, 'candidates': candidates})
        logger.info('pr_recommender: published pr candidates')

    async def on_pr_candidates(self, message):
        repo = message['repo']
        candidates = message['candidates']
        # fetch quality & security reports from memory
        scored = []
        for c in candidates:
            # read previous analysis from memory (if any)
            scored.append({'candidate': c, 'score': 80})
        self.memory.write_event('pr.ranked', {'repo': repo, 'ranked': scored})
        await self.broker.publish('pr.ranked', {'repo': repo, 'ranked': scored})
