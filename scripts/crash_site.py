"""Layer 3 sedan: wall pivot in metres; aim at the rear, not the bag target."""
from ingress_sites import Site


# Reuse the Survey Scope claim in its original bay. The skirting projects
# 15 mm from this plane. Local -Y reaches the bumper at 3.80 m and skids at 6 m.
KEY = "annex-3-1-3"
SITE = Site(3, -336.0, -714.08, "IngressCrash")
