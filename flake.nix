{
  description = "A very basic flake";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs?ref=nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
        py = pkgs.python312;
      in {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            py
            uv
            python312Packages.ipython
            pkg-config
            gcc
            openssl
            zlib
            libffi

            postgresql
            texliveSmall
          ];

          shellHook = ''
            export VENV_DIR="venv"
            export LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath [ pkgs.openssl pkgs.zlib pkgs.libffi pkgs.stdenv.cc.cc.lib ]}:$LD_LIBRARY_PATH"

            if [ ! -d "$VENV_DIR" ]; then
              uv venv --python ${py}/bin/python "$VENV_DIR"
            fi

            . "$VENV_DIR/bin/activate"

            if [ ! -f "$VENV_DIR/.requirements-installed" ] || [ requirements.txt -nt "$VENV_DIR/.requirements-installed" ]; then
              uv pip install --upgrade pip setuptools wheel
              uv pip install -r requirements.txt
              touch "$VENV_DIR/.requirements-installed"
            fi

            echo "Dev shell ready: $VENV_DIR"
          '';
        };
      });
}
