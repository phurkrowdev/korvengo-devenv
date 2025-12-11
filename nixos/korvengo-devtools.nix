{ config, pkgs, ... }:

{
  # Docker Engine
  virtualisation.docker = {
    enable = true;
    enableNvidia = true; # Critical for Ollama GPU passthrough
    autoPrune.enable = true;
  };

  # Essential User Groups
  users.users.phurkrow.extraGroups = [ "networkmanager" "wheel" "docker" ];

  # System Packages
  environment.systemPackages = with pkgs; [
    # Core
    git
    vim
    wget
    curl
    
    # Multiplexers
    tmux
    
    # Archives
    zip
    unzip
    
    # System Monitor
    htop
    btop
    
    # Network
    nmap
  ];

  # Enable SSH
  services.openssh.enable = true;
}
