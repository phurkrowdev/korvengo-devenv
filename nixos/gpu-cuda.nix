{ config, pkgs, ... }:

{
  # Constraint: Force CUDA Toolkit 11 for GTX 1060 compatibility if needed, 
  # or generally enable CUDA support in nixpkgs.
  
  nixpkgs.config = {
    allowUnfree = true;
    cudaSupport = true;
  };

  # We strictly enforce packages that depend on CUDA 11 where possible if 12 is unstable on Pascal.
  # However, modern NixOS unstable often defaults to newer CUDA. 
  # We provide an overlay or specific package set in the devshells (refer to flake.nix).
  # Here purely system-level config:

  environment.systemPackages = with pkgs; [
    cudatoolkit_11 # Explicitly installing toolkit 11
    nvtopPackages.nvidia # GPU monitoring
    # linuxPackages.nvidia_x11 # Driver is handled by hardware.nvidia.package
  ];
  
  # Environment variables for CUDA 11
  environment.variables = {
    CUDA_PATH = "${pkgs.cudatoolkit_11}";
    LD_LIBRARY_PATH = "${pkgs.linuxPackages.nvidia_x11}/lib:${pkgs.ncurses5}/lib";
  };
}
