{
  description = "Korvengo Mission Control :: Monorepo Root";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
    # Solana often needs specific versions or overlays, but we'll start with nixpkgs
    foundry.url = "github:shazow/foundry.nix/monthly";
  };

  outputs = { self, nixpkgs, flake-utils, foundry, ... }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs {
          inherit system;
          config.allowUnfree = true;
        };
      in
      {
        devShells = {
          # Default shell
          default = pkgs.mkShell {
            buildInputs = with pkgs; [
              git
              vim
              htop
              nixpkgs-fmt
            ];
            shellHook = ''
              echo ">> Korvengo Root Shell Active"
            '';
          };

          # Ethereum: Foundry, Hardhat context
          ethereum = pkgs.mkShell {
            buildInputs = [
              foundry.defaultPackage.${system}
              pkgs.nodejs_20
              pkgs.yarn
            ];
            shellHook = ''
              echo ">> Context: Ethereum (Foundry)"
            '';
          };

          # Solana: Rust, Anchor, Solana CLI
          solana = pkgs.mkShell {
            buildInputs = with pkgs; [
              rustc
              cargo
              pkg-config
              openssl
              udev
              llvmPackages.libclang
              # Note: Solana packages might be unstable or require overlay in some nixpkgs revisions
              # We stick to base pkgs for now, user might install solana-cli binary manually or via specialized flake
              # Attempting to use nixpkgs version if available
              solana-cli
            ];
            LIBCLANG_PATH = "${pkgs.llvmPackages.libclang.lib}/lib";
            shellHook = ''
              echo ">> Context: Solana (Rust/Anchor)"
            '';
          };

          # AI: Python, CUDA deps
          ai = pkgs.mkShell {
            buildInputs = with pkgs; [
              python311
              python311Packages.pip
              python311Packages.virtualenv
              cudaPackages_11.cudatoolkit
            ];
            shellHook = ''
              echo ">> Context: AI (Python + CUDA 11)"
              export LD_LIBRARY_PATH=${pkgs.cudaPackages_11.cudatoolkit}/lib:$LD_LIBRARY_PATH
            '';
          };
          
          # Agents: UnifAI SDK Context
          agents = pkgs.mkShell {
             buildInputs = with pkgs; [
               python311
               nodejs_20
               docker-compose
             ];
             shellHook = ''
               echo ">> Context: Agents (UnifAI SDK)"
             '';
          };
        };
      }
    );
}
