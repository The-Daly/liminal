"""Import the reusable range reload prop without touching the weapon studies."""
from unreal_expedition_models import import_field_mesh
from unreal_armory_finishes import apply


if __name__ == "__main__":
    apply(import_field_mesh("SM_LD_TrainingCase", "ARMORY"))
    print("LD: TRAINING CASE IMPORTED")
