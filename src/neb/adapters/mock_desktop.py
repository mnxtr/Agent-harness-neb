"""Synthetic editor, no real desktop, filesystem, network or subprocess access."""
from neb.contracts import CapabilitySpec, Effect
from neb.kernel.ports import Capability


class MockDesktop:
    def __init__(self, initial: str = ""):
        self.text = initial

    def capabilities(self) -> tuple[Capability, ...]:
        def read_validate(args):
            if args:
                raise ValueError("read_text takes no arguments")

        def set_validate(args):
            if set(args) != {"text"} or type(args["text"]) is not str:
                raise ValueError("set_text requires a text string")
            if len(args["text"]) > 4096:
                raise ValueError("text too long")

        def set_text(args):
            self.text = args["text"]
            return True

        return (
            Capability(CapabilitySpec("mock.read_text", Effect.READ_ONLY),
                       read_validate, lambda _: self.text,
                       lambda _, result: result == self.text),
            Capability(CapabilitySpec("mock.set_text", Effect.MUTATING),
                       set_validate, set_text,
                       lambda args, result: result is True and self.text == args["text"]),
        )
