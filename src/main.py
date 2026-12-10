import asyncio

from viam.module.module import Module

from models.always_running_arm import AlwaysRunningArm  # noqa: F401

if __name__ == "__main__":
    asyncio.run(Module.run_from_registry())
