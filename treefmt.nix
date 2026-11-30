{...}: {
  projectRootFile = "flake.nix";
  programs.alejandra.enable = true;
  programs.ruff-format.enable = true;
  programs.ruff-check.enable = true;
}
