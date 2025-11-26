# agents/human_interaction_agent.py
from services.observability import get_logger

logger = get_logger('human_interaction')

class HumanInteractionAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        broker.subscribe('pr.ranked', self.on_ranked)
        broker.subscribe('governance.decision', self.on_decision)

    async def on_ranked(self, message):
        repo = message['repo']
        ranked = message['ranked']
        # For demo: log recommended top candidate
        top = ranked[0] if ranked else None
        if top:
            logger.info(f'Recommendation: top PR candidate {top}')

    async def on_decision(self, message):
        logger.info(f'Governance decision: {message}')
