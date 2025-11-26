# agents/executor_agent.py
"""
Executor agent: centralizes safe execution of tools (static analysis, test runner) to avoid duplicated code.
It receives requests like {'tool': 'bandit', 'target': '/tmp/repo'} and runs them.
"""

from services.observability import get_logger
from tools.static_analysis_tool import StaticAnalysisTool
from tools.sandbox_runner import run_pytest_in_sandbox

logger = get_logger("executor")

class ExecutorAgent:
    def __init__(self, broker, memory, config=None):
        self.broker = broker
        self.memory = memory
        self.static = StaticAnalysisTool()
        broker.subscribe("exec.request", self.on_exec)

    async def on_exec(self, message):
        req = message.get("request", {})
        tool = req.get("tool")
        target = req.get("target")
        if tool == "bandit":
            result = self.static.run_bandit(target)
            self.memory.write_event("exec.result", {"tool":"bandit","target":target,"result":result})
            await self.broker.publish("exec.result", {"tool":"bandit","target":target,"result":result})
        elif tool == "pytest":
            res = run_pytest_in_sandbox(target)
            self.memory.write_event("exec.result", {"tool":"pytest","target":target,"result":res})
            await self.broker.publish("exec.result", {"tool":"pytest","target":target,"result":res})
        else:
            self.memory.write_event("exec.result", {"tool":tool, "target":target, "result":{"error": "unknown tool"}})
            await self.broker.publish("exec.result", {"tool":tool, "target":target, "result":{"error": "unknown tool"}})
