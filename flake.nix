{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
    systems.url = "github:nix-systems/default";

    devenv = {
      url = "github:cachix/devenv";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    treefmt-nix = {
      url = "github:numtide/treefmt-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs = {
    self,
    nixpkgs,
    devenv,
    systems,
    treefmt-nix,
    ...
  } @ inputs: let
    forEachSystem = nixpkgs.lib.genAttrs (import systems);

    eachSystem = f: nixpkgs.lib.genAttrs (import systems) (system: f nixpkgs.legacyPackages.${system});

    treefmtEval = eachSystem (pkgs: treefmt-nix.lib.evalModule pkgs ./treefmt.nix);
  in {
    packages = forEachSystem (system: {
      devenv-up = self.devShells.${system}.default.config.procfileScript;
      devenv-test = self.devShells.${system}.default.config.test;
    });

    formatter = forEachSystem (system: treefmtEval.${system}.config.build.wrapper);

    devShells =
      forEachSystem
      (system: let
        pkgs = import nixpkgs {
          inherit system;
        };
      in {
        default = devenv.lib.mkShell {
          inherit inputs pkgs;
          modules = [
            {
              packages = with pkgs; [
                graphviz-nox
                zlib
                ruff
              ];

              env.NIX_LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath (with pkgs; [
                gcc-unwrapped
                zlib
              ]);

              env.LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath (with pkgs; [
                gcc-unwrapped
                zlib
              ]);

              env.MPLBACKEND = "TkAgg";

              languages.python = {
                enable = true;

                package = pkgs.python314.withPackages (python-pkgs:
                  with python-pkgs; [
                    tkinter
                  ]);

                venv.enable = true;

                uv = {
                  enable = true;
                  sync.enable = true;
                };

                libraries = with pkgs; [
                  glib
                  graphviz-nox
                  libxext
                  libx11
                  libxrender
                  zlib
                ];
              };
            }
          ];
        };
      });
  };
}
