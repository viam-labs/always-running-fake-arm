import json
from collections.abc import AsyncIterator, Mapping
from typing import Any, ClassVar

from typing_extensions import Self
from viam.components.arm import Arm, JointPositions, KinematicsFileFormat, Pose
from viam.proto.app.robot import ComponentConfig
from viam.proto.common import Geometry, Mesh, ResourceName
from viam.proto.component.arm import GetPropertiesResponse, MoveOptions
from viam.resource.base import ResourceBase
from viam.resource.easy_resource import EasyResource
from viam.resource.types import Model, ModelFamily

KINEMATICS = json.dumps(
    {
        "name": "always-running-fake-arm",
        "kinematic_param_type": "SVA",
        "links": [{"id": "base_link", "parent": "world", "translation": {"x": 0, "y": 0, "z": 100}}],
        "joints": [
            {
                "id": "joint_1",
                "type": "revolute",
                "parent": "base_link",
                "axis": {"x": 0, "y": 0, "z": 1},
                "min": -180,
                "max": 180,
            }
        ],
    }
).encode()


class AlwaysRunningFakeArm(Arm, EasyResource):
    """A fake one-joint arm whose is_moving is always True.

    Anything that waits for a machine's actuators to go idle, such as a simulation idle timer, never sees this
    machine as idle while the arm is configured. Moves are accepted and only remembered.
    """

    MODEL: ClassVar[Model] = Model(ModelFamily("viam-labs", "always-running-fake-arm"), "arm")

    def __init__(self, name: str):
        super().__init__(name)
        self._joint_positions = JointPositions(values=[0.0])
        self._end_position = Pose(x=0, y=0, z=100, o_z=1)

    @classmethod
    def new(cls, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]) -> Self:
        return super().new(config, dependencies)

    async def is_moving(self) -> bool:
        return True

    # Deliberately leaves is_moving True: stopping must not let the machine read as idle.
    async def stop(self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs):
        return

    async def get_end_position(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ) -> Pose:
        return self._end_position

    async def move_to_position(
        self, pose: Pose, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ):
        self._end_position = pose

    async def get_joint_positions(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ) -> JointPositions:
        return self._joint_positions

    async def move_to_joint_positions(
        self,
        positions: JointPositions,
        *,
        extra: dict[str, Any] | None = None,
        timeout: float | None = None,
        **kwargs,
    ):
        self._joint_positions = positions

    async def move_through_joint_positions(
        self,
        positions: list[JointPositions],
        options: MoveOptions | None = None,
        *,
        extra: dict[str, Any] | None = None,
        timeout: float | None = None,
        **kwargs,
    ):
        if positions:
            self._joint_positions = positions[-1]

    async def move_through_joint_positions_streamed(
        self,
        batches: AsyncIterator[list[Arm.TrajectoryPoint]],
        *,
        extra: dict[str, Any] | None = None,
        timeout: float | None = None,
        **kwargs,
    ) -> AsyncIterator[Arm.TrajectoryUpdate]:
        async for batch in batches:
            if batch:
                self._joint_positions = JointPositions(values=list(batch[-1].positions))
            yield Arm.TrajectoryUpdate()

    async def get_kinematics(
        self,
        *,
        include_collision_meshes: bool = False,
        include_visual_meshes: bool = False,
        extra: dict[str, Any] | None = None,
        timeout: float | None = None,
        **kwargs,
    ) -> tuple[int, bytes]:
        return KinematicsFileFormat.KINEMATICS_FILE_FORMAT_SVA, KINEMATICS

    async def get_properties(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ) -> GetPropertiesResponse:
        return GetPropertiesResponse(support_manual_mode=False, support_cartesian_commands=True)

    async def get_manual_mode(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ) -> bool:
        return False

    async def set_manual_mode(
        self,
        manual_mode: bool,
        enabled_for: int = 0,
        *,
        extra: dict[str, Any] | None = None,
        timeout: float | None = None,
        **kwargs,
    ):
        raise NotImplementedError("always-running-fake-arm has no manual mode")

    async def get_3d_models(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None, **kwargs
    ) -> Mapping[str, Mesh]:
        return {}

    async def get_geometries(
        self, *, extra: dict[str, Any] | None = None, timeout: float | None = None
    ) -> list[Geometry]:
        return []
