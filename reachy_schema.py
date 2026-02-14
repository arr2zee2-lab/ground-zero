
from pydantic import BaseModel, Field

class ReachyRightArm(BaseModel):
    """
    Represents the joint configuration for Reachy's right arm.
    All joint values are in radians.
    """
    r_shoulder_pitch: float = Field(..., description="Right shoulder pitch joint angle in radians.")
    r_shoulder_roll: float = Field(..., description="Right shoulder roll joint angle in radians.")
    r_arm_yaw: float = Field(..., description="Right arm yaw joint angle in radians.")
    r_elbow_pitch: float = Field(..., description="Right elbow pitch joint angle in radians.")
    r_forearm_yaw: float = Field(..., description="Right forearm yaw joint angle in radians.")
    r_wrist_pitch: float = Field(..., description="Right wrist pitch joint angle in radians.")
    r_wrist_roll: float = Field(..., description="Right wrist roll joint angle in radians.")

class ReachyLeftArm(BaseModel):
    """
    Represents the joint configuration for Reachy's left arm.
    All joint values are in radians.
    """
    l_shoulder_pitch: float = Field(..., description="Left shoulder pitch joint angle in radians.")
    l_shoulder_roll: float = Field(..., description="Left shoulder roll joint angle in radians.")
    l_arm_yaw: float = Field(..., description="Left arm yaw joint angle in radians.")
    l_elbow_pitch: float = Field(..., description="Left elbow pitch joint angle in radians.")
    l_forearm_yaw: float = Field(..., description="Left forearm yaw joint angle in radians.")
    l_wrist_pitch: float = Field(..., description="Left wrist pitch joint angle in radians.")
    l_wrist_roll: float = Field(..., description="Left wrist roll joint angle in radians.")

class ReachyHeadOrbita(BaseModel):
    """
    Represents the joint configuration for Reachy's head (Orbita).
    All joint values are in radians.
    """
    neck_roll: float = Field(..., description="Neck roll joint angle in radians.")
    neck_pitch: float = Field(..., description="Neck pitch joint angle in radians.")
    neck_yaw: float = Field(..., description="Neck yaw joint angle in radians.")

class ReachyGrippers(BaseModel):
    """
    Represents the state of Reachy's grippers.
    Values represent the opening state (0.0 for closed, 1.0 for open, or actual position in radians/meters depending on specific gripper type, usually normalized or force feedback).
    For this schema, we assume a float value representing the state.
    """
    r_gripper: float = Field(..., description="Right gripper state (e.g., position or force).")
    l_gripper: float = Field(..., description="Left gripper state (e.g., position or force).")

if __name__ == "__main__":
    # Test block to verify the schema and output JSON
    try:
        right_arm = ReachyRightArm(
            r_shoulder_pitch=0.0,
            r_shoulder_roll=0.0,
            r_arm_yaw=0.0,
            r_elbow_pitch=-1.57,
            r_forearm_yaw=0.0,
            r_wrist_pitch=0.0,
            r_wrist_roll=0.0
        )
        
        left_arm = ReachyLeftArm(
            l_shoulder_pitch=0.0,
            l_shoulder_roll=0.0,
            l_arm_yaw=0.0,
            l_elbow_pitch=-1.57,
            l_forearm_yaw=0.0,
            l_wrist_pitch=0.0,
            l_wrist_roll=0.0
        )
        
        head = ReachyHeadOrbita(
            neck_roll=0.0,
            neck_pitch=0.5,
            neck_yaw=0.0
        )
        
        grippers = ReachyGrippers(
            r_gripper=0.5,
            l_gripper=0.5
        )

        print("--- Reachy Right Arm JSON ---")
        print(right_arm.model_dump_json(indent=2))
        
        print("\n--- Reachy Left Arm JSON ---")
        print(left_arm.model_dump_json(indent=2))
        
        print("\n--- Reachy Head JSON ---")
        print(head.model_dump_json(indent=2))
        
        print("\n--- Reachy Grippers JSON ---")
        print(grippers.model_dump_json(indent=2))
        
        print("\n[SUCCESS] Schema verification complete. JSON output generated successfully.")
        
    except Exception as e:
        print(f"\n[ERROR] Schema verification failed: {e}")
