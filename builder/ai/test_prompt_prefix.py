"""Bob's prompt prefix: his system prompt, then the schemas of Builder's tools. The provider caches it, and
it is most of what Bob reads, so a change to it changes how Bob works. Change it on purpose only: compare
the change with builder.ai.eval, then put the new digest in PREFIX_SHA256."""

import hashlib
import importlib
import json

from frappe.tests import UnitTestCase

from builder.ai.agent.registry import TOOL_MODULES, ToolRegistry
from builder.ai.prompts import Prompts

PREFIX_SHA256 = "3827520c8d0cc8d52b126a07805e737c66bacf2836517ad4940f37daeb1ac0f1"


def get_prefix() -> str:
	"""Builder's own part only: installed apps add their guides and tools after it."""
	registry = ToolRegistry()
	for name in TOOL_MODULES:
		registry.extend(importlib.import_module(f"builder.ai.agent.tools.{name}").TOOLS)
	return Prompts.AGENT_SYSTEM + "\n" + json.dumps(registry.schemas())


class TestPromptPrefix(UnitTestCase):
	def test_bob_reads_the_prefix_the_evals_measured(self):
		digest = hashlib.sha256(get_prefix().encode()).hexdigest()

		self.assertEqual(
			digest,
			PREFIX_SHA256,
			"Bob's prompt prefix changed. Compare the change with builder.ai.eval, then set PREFIX_SHA256.",
		)
