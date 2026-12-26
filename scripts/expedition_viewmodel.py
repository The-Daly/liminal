"""Service Halls first-person prop. Camera-local meters, no placement offset."""

# Center and full extents, +X forward, +Y right, +Z up. The shapes are
# exaggerated for the projected silhouette, not a world-scale pickup.
PARTS = [
    # Stepped gunmetal shell, dark nose and a band of old safety paint.
    (.441, .143, -.087, .278, .064, .050, "metal"),
    (.444, .143, -.062, .264, .050, .014, "roof"),
    (.583, .143, -.088, .034, .060, .058, "ink"),
    (.549, .143, -.085, .023, .066, .065, "ochre"),
    (.555, .126, -.052, .010, .014, .003, "metal"),
    (.488, .111, -.079, .105, .006, .011, "ochre"),
    (.461, .107, -.077, .019, .003, .006, "cement"),

    # Raised front marker and split, paint-tipped rear silhouette.
    (.569, .143, -.048, .026, .012, .020, "ink"),
    (.555, .143, -.042, .004, .006, .006, "mint"),
    (.330, .126, -.052, .029, .014, .024, "ink"),
    (.330, .160, -.052, .029, .014, .024, "ink"),
    (.315, .126, -.047, .004, .007, .006, "bone"),
    (.315, .160, -.047, .004, .007, .006, "bone"),

    # Recessed-looking heel, worn edge and three ribs on the camera side.
    (.302, .143, -.086, .013, .052, .038, "ink"),
    (.295, .143, -.083, .006, .038, .020, "metal"),
    (.291, .132, -.079, .003, .012, .004, "cement"),
    (.331, .111, -.086, .010, .008, .040, "ink"),
    (.352, .111, -.086, .010, .008, .040, "ink"),
    (.373, .111, -.086, .010, .008, .040, "ink"),

    # Underside and open rectangular guard.
    (.425, .143, -.115, .222, .053, .020, "ink"),
    (.369, .143, -.172, .069, .055, .110, "metal"),
    (.524, .118, -.149, .014, .019, .068, "metal"),
    (.461, .118, -.181, .130, .017, .012, "ink"),

    # Dark glove liner, three wrapped finger pads and a stepped thumb.
    (.370, .141, -.184, .112, .087, .096, "ink"),
    (.413, .110, -.170, .048, .063, .019, "olive"),
    (.408, .106, -.194, .049, .064, .019, "olive"),
    (.399, .109, -.217, .047, .065, .019, "olive"),
    (.348, .115, -.166, .072, .046, .054, "olive"),
    (.383, .108, -.150, .060, .039, .030, "olive"),
    (.384, .095, -.136, .037, .021, .007, "metal"),
    (.321, .162, -.173, .076, .093, .080, "metal"),
    (.346, .188, -.144, .057, .052, .047, "olive"),

    # Folded station sleeve and a reinforced cuff running off the bottom.
    (.241, .198, -.190, .137, .107, .111, "blue"),
    (.289, .177, -.180, .046, .097, .093, "ink"),
    (.285, .180, -.180, .030, .108, .102, "olive"),
    (.252, .196, -.151, .012, .102, .039, "bone"),
    (.280, .154, -.130, .035, .024, .013, "ochre"),
    (.280, .154, -.122, .011, .013, .006, "metal"),
]

# Flash anchor, just clear of the flat forward face.
MUZZLE = (.605, .143, -.088)
