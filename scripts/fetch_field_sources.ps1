# Authoring inputs only. Gameplay reads the checked-in Unreal assets.
$ErrorActionPreference = "Stop"
$root = Join-Path (Split-Path -Parent $PSScriptRoot) "Saved"
$hashes = @{
    'eye-left-closure.target' = 'E38CB77FD888DE3D0D944EFE6F3511BF3CA4076B0397FA7C840D8368F08205C2'
    'eye-right-closure.target' = '58FAF2C199272BFD87478EA122CDAA4B4B8669505BE0D75F777C5471527B2B15'
    'african-male-young.target' = '894ABC1FBB3D28543A51FEF16F89D5D4BDF9AA2E1534413339811A3D47818B7D'
    'base.obj' = '8E761E6624B8F54536409135D1636DA63B32486A90D4897F84E121D144F6FB4C'
    'brown_eye.png' = '4659691C7295AD6206C78B003E5FD0E5F91DCD53032FA914A229BB48CABE424B'
    'caucasian-female-young.target' = '118379F6E8BA9266247FDB8788A20E1DF40A239F97CED0B9905BCBCC74F6E820'
    'caucasian-male-old.target' = 'B0D2B1D58CBA0358AF59833740E70229265F7DA1C20A11240F4123B7192CFD6D'
    'caucasian-male-young.target' = '70E228BA7164737DAE664454394536FC5935FA48D333C1A97D77E2DC6EACC5F5'
    'high-poly.mhclo' = 'B183CFE37120AB726F9B3F2EA6CD3A64C44CE7B4BD91A77C841CF70C04F83A0D'
    'high-poly.obj' = 'DA2493215B708A344C33DC72F2A9A5B8FA985DCC5A70AD3B208995CF871DA8E1'
    'mh_cc0.zip' = 'B542127A8E25547C7C29C19F2D1D2ADB9A664C80396ECD694095DBC8028A0107'
    'denim_fabric_diff_1k.jpg' = 'D6D0254E2C90768482B0BE8CFDC16E18117ACC92BAD00D406FD4B9BE24FACDEC'
    'denim_fabric_nor_dx_1k.jpg' = '89C2D934CD4433F2CE5D58C0570167A831DDAF4C9EC0BFEFBF6E91FE3B640E9D'
    'denim_fabric_rough_1k.jpg' = '51B971B7E83D733D88940BE2A417C6CE8EA3A82C27A7CB3525F4BACC97AAD2B7'
    'metal_plate_02_diff_1k.jpg' = '6E80877D0E9D5973D96298C6091DF7ACE906B0A6760AFC4F3592E4855F3F1D4C'
    'metal_plate_02_nor_dx_1k.jpg' = '51E1F102BD522CA51CAB51EFFE247C3252848A1AE7E4B105C0463F246B73FEA9'
    'metal_plate_02_rough_1k.jpg' = '73A6BD6393F6DE7BE42058584C2D382F2A3E9148CEABC2D02E748E2C860E74D1'
    'plywood_diff_1k.jpg' = '800905650FC6CAB2FE7C77C41851F8EA89669F1287AD5CE67C48F435654C0AF8'
    'plywood_nor_dx_1k.jpg' = '41D49B74FB960149E97A616DE94D50C57B3EBCA917C8E7490B69FD61356D75E0'
    'plywood_rough_1k.jpg' = 'C4600551FA90BF1222DE07B5D92E09456501F0449A4F315C203770BFCBD97AAF'
}

function Get-FieldSource($folder, $url, $name) {
    $dir = Join-Path $root $folder
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    $file = Join-Path $dir $name
    $download = -not (Test-Path -LiteralPath $file)
    $candidate = $file
    if ($download) {
        $candidate = "$file.part"
        curl.exe -fsSL --retry 2 $url -o $candidate
        if ($LASTEXITCODE -ne 0) { throw "Download failed: $url" }
    }
    if ((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash -ne $hashes[$name]) {
        throw "Unexpected source: $candidate. Check the upstream version before rebuilding."
    }
    if ($download) { Move-Item -LiteralPath $candidate -Destination $file }
    Write-Output "Verified $name"
}

Get-FieldSource Models "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip" "mh_cc0.zip"
$data = "https://raw.githubusercontent.com/makehumancommunity/makehuman/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data"
foreach ($id in @(
    "targets/expression/units/caucasian/eye-left-closure.target",
    "targets/expression/units/caucasian/eye-right-closure.target",
    "3dobjs/base.obj", "eyes/high-poly/high-poly.obj", "eyes/high-poly/high-poly.mhclo",
    "eyes/materials/brown_eye.png", "targets/macrodetails/caucasian-male-young.target",
    "targets/macrodetails/african-male-young.target", "targets/macrodetails/caucasian-female-young.target",
    "targets/macrodetails/caucasian-male-old.target"
)) {
    Get-FieldSource Models "$data/$id" ($id.Split('/')[-1])
}
foreach ($id in @("plywood", "metal_plate_02", "denim_fabric")) {
    foreach ($kind in @("diff", "nor_dx", "rough")) {
        $name = "$($id)_$($kind)_1k.jpg"
        Get-FieldSource LevelSurfaces "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$id/$name" $name
    }
}
