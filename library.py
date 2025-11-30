# --- GROMACS DATA ---
GROMACS_DATA = {
    "pdb2gmx": {
        "title": "Generate Topology",
        "code": "gmx pdb2gmx -f protein.pdb -o processed.gro -water spce",
        "desc": "Converts a PDB file into GROMACS topology (.top) and structure (.gro).",
        "example": "💡Tip: When asked, choose Force Field '6' (Amber99SB) and Water '1' (TIP3P).",
        "video": "https://youtu.be/video_link_here"
    },
    "editconf": {
        "title": "Define Box",
        "code": "gmx editconf -f processed.gro -o newbox.gro -c -d 1.0 -bt cubic",
        "desc": "Creates the simulation box. '-d 1.0' adds 1.0nm distance from protein to box edge.",
        "example": "💡Tip: Use '-bt triclinic' for a more efficient box shape."
    },
    "solvate": {
        "title": "Add Water",
        "code": "gmx solvate -cp newbox.gro -cs spc216.gro -o solvated.gro -p topol.top",
        "desc": "Fills the empty space in the box with water molecules.",
        "example": "Warning: Check your topol.top file afterwards."
    },
    "ions": {
        "title": "Add Ions",
        "code": "gmx grompp -f ions.mdp -c solvated.gro -p topol.top -o ions.tpr\ngmx genion -s ions.tpr -o solvated_ions.gro -p topol.top -pname NA -nname CL -neutral",
        "desc": "Replaces random water molecules with ions to neutralize the system charge.",
        "example": "💡Tip: Select group 'SOL' (Solvent) when prompted."
    },
    "em": {
        "title": "Energy Minimization",
        "code": "gmx grompp -f minim.mdp -c solvated_ions.gro -p topol.top -o em.tpr\ngmx mdrun -v -deffnm em",
        "desc": "Relaxes the structure to remove steric clashes (bad overlaps).",
        "example": "💡Success: Look for 'Maximum force < 1000.0 kJ/mol/nm' in the logs."
    },
    "nvt": {
        "title": "NVT Equilibration",
        "code": "gmx grompp -f nvt.mdp -c em.gro -r em.gro -p topol.top -o nvt.tpr\ngmx mdrun -v -deffnm nvt",
        "desc": "Stabilizes the temperature of the system.",
        "example": "💡Note: Steps usually take 100ps to stabilize."
    },
    "npt": {
        "title": "NPT Equilibration",
        "code": "gmx grompp -f npt.mdp -c nvt.gro -r nvt.gro -t nvt.cpt -p topol.top -o npt.tpr\ngmx mdrun -v -deffnm npt",
        "desc": "Stabilizes the pressure of the system.",
        "example": "💡Note: Density should stabilize around 1000 kg/m^3 for water."
    },
    "md": {
        "title": "Production MD",
        "code": "gmx grompp -f md.mdp -c npt.gro -t npt.cpt -p topol.top -o md_0_1.tpr\ngmx mdrun -v -deffnm md_0_1",
        "desc": "Runs the actual simulation for data collection.",
        "example": "Tip: Use -nb gpu to accelerate calculation."
    },
# --- ANALYSIS TOOLS ---
    "rms": {
        "title": "RMSD (Stability)",
        "code": "gmx rms -s md_0_1.tpr -f md_0_1.xtc -o rmsd.xvg -tu ns",
        "desc": "Calculates Root Mean Square Deviation. Used to check if the protein structure has stabilized.",
        "example": "💡Tip: Select 'Backbone' for both least squares fit and calculation."
    },
    "rmsf": {
        "title": "RMSF (Flexibility)",
        "code": "gmx rmsf -s md_0_1.tpr -f md_0_1.xtc -o rmsf.xvg -res",
        "desc": "Calculates Root Mean Square Fluctuation per residue. Shows which parts of the protein move the most.",
        "example": "💡Tip: Select 'C-alpha' to see the flexibility of the main chain."
    },
    "gyrate": {
        "title": "Radius of Gyration",
        "code": "gmx gyrate -s md_0_1.tpr -f md_0_1.xtc -o gyrate.xvg",
        "desc": "Measures how compact the protein is. Useful for detecting unfolding.",
        "example": "💡Tip: A steady value means the protein shape is stable."
    },
    "sasa": {
        "title": "SASA (Surface Area)",
        "code": "gmx sasa -s md_0_1.tpr -f md_0_1.xtc -o sasa.xvg",
        "desc": "Solvent Accessible Surface Area. Measures how much of the protein is exposed to water.",
        "example": "💡Tip: Select 'Protein' to calculate the total surface area."
    },
    "hbond": {
        "title": "H-Bonds",
        "code": "gmx hbond -s md_0_1.tpr -f md_0_1.xtc -num hbnum.xvg",
        "desc": "Counts the number of hydrogen bonds over time.",
        "example": "💡Tip: You can analyze Protein-Protein or Protein-Water bonds."
    }
}

# --- LINUX CHEAT SHEET (FROM PDF) ---
LINUX_DATA = {
    # 1. System Info
    "sys_info": {
        "title": "System Info",
        "code": "uname -a\ncat /etc/os-release",
        "desc": "Shows kernel version and distribution information[cite: 30].",
        "example": "Use this to check if you are on Ubuntu or CentOS."
    },
    "sys_time": {
        "title": "Date & Uptime",
        "code": "date\nuptime",
        "desc": "Shows current date/time and how long the system has been running[cite: 40, 69].",
        "example": "Useful to check if the server rebooted recently."
    },
    "sys_power": {
        "title": "Shutdown/Reboot",
        "code": "shutdown -h now\nreboot",
        "desc": "Immediately shuts down or restarts the system[cite: 249].",
        "example": "Warning: Save all work before running this."
    },

    # 2. Hardware Info
    "hw_cpu": {
        "title": "CPU Info",
        "code": "lscpu\ncat /proc/cpuinfo",
        "desc": "Displays architecture and detailed information about the CPU[cite: 314].",
        "example": "Check this to see how many cores you have for GROMACS."
    },
    "hw_mem": {
        "title": "Memory (RAM)",
        "code": "free -h",
        "desc": "Displays free and used memory in human-readable format[cite: 316].",
        "example": "If 'used' is high, your simulation might crash."
    },

    # 3. Users & Groups
    "user_create": {
        "title": "Create User",
        "code": "sudo useradd [username]\nsudo passwd [username]",
        "desc": "Creates a new user account and sets their password[cite: 128, 139].",
        "example": "Replace [username] with the student's name."
    },
    "user_who": {
        "title": "Who is online",
        "code": "who\nwhoami",
        "desc": "Shows who is logged in and displays your current username[cite: 37, 240].",
        "example": "Useful to see if other students are using the server."
    },

    # 4. File Management
    "file_list": {
        "title": "List Files",
        "code": "ls -latr",
        "desc": "Lists files showing details (l), all files (a), sorted by time reverse (tr)[cite: 124, 126].",
        "example": "Best command to see the most recently created files at the bottom."
    },
    "file_create": {
        "title": "Create File/Dir",
        "code": "mkdir [dir_name]\ntouch [file_name]",
        "desc": "Creates a new directory or an empty file[cite: 15, 152].",
        "example": "mkdir simulation_1"
    },
    "file_remove": {
        "title": "Delete",
        "code": "rm [file]\nrm -rf [directory]",
        "desc": "Removes files. Use -rf to force delete directories recursively[cite: 22, 44].",
        "example": "⚠️Dangerous: Deleted files cannot be recovered."
    },
    "file_move": {
        "title": "Move/Copy",
        "code": "cp [source] [dest]\nmv [source] [dest]",
        "desc": "Copies or Moves files. mv is also used to rename files[cite: 52, 72].",
        "example": "cp topol.top topol_backup.top"
    },

    # 5. File Viewing
    "view_cat": {
        "title": "View Content",
        "code": "cat [filename]\nless [filename]",
        "desc": "cat dumps the whole file. less allows scrolling[cite: 153, 158].",
        "example": "Use 'less' for long log files."
    },
    "view_head": {
        "title": "Head/Tail",
        "code": "head -n 10 [file]\ntail -n 10 [file]",
        "desc": "Shows the first or last 10 lines of a file[cite: 155, 156].",
        "example": "tail -f md.log (Follows the log live)."
    },

    # 6. Permissions
    "perm_chmod": {
        "title": "Change Mode",
        "code": "chmod 755 [file]\nchmod +x [script.sh]",
        "desc": "Changes file read/write/execute permissions[cite: 407].",
        "example": "Required to make a bash script executable."
    },
    "perm_chown": {
        "title": "Change Owner",
        "code": "sudo chown user:group [file]",
        "desc": "Changes the owner and group of a file[cite: 353].",
        "example": "Use this if a student cannot access their own files."
    },

    # 7. Search
    "search_grep": {
        "title": "Grep (Text)",
        "code": "grep 'keyword' [filename]",
        "desc": "Searches for a text pattern inside files[cite: 100].",
        "example": "grep 'Error' md.log"
    },
    "search_find": {
        "title": "Find (File)",
        "code": "find /path -name '[filename]'",
        "desc": "Searches for a file by name within a directory[cite: 80].",
        "example": "find . -name '*.xtc' (Finds all trajectory files)."
    },

    # 8. File Transfer
    "trans_scp": {
        "title": "SCP (Secure Copy)",
        "code": "scp [source_file] [user]@[remote_host]:[destination_path]",
        "desc": "Copy a file to a server directory securely over SSH.",
        "example": "scp protein.pdb root@164.90.122.55:/root/simulations/"
    },
    "trans_rsync": {
        "title": "Rsync (Sync)",
        "code": "rsync -a [source_directory] [user]@[remote_host]:[destination_directory]",
        "desc": "Synchronize the contents of a directory with a backup directory.",
        "example": "rsync -a data/ user@server:/backup/data/"
    },
    "trans_wget": {
        "title": "Wget (Download)",
        "code": "wget [link]",
        "desc": "Download files from FTP or web servers.",
        "example": "wget https://files.rcsb.org/download/1AKI.pdb"
    },
    "trans_curl": {
        "title": "Curl",
        "code": "curl -O [link]",
        "desc": "Transfer data to or from a server with various protocols.",
        "example": "curl -O https://example.com/dataset.zip"
    },
    "trans_ftp": {
        "title": "FTP (Legacy)",
        "code": "ftp [remote_host]",
        "desc": "Transfer files between local and remote systems interactively.",
        "example": "⚠Warning: FTP is not encrypted. Use SFTP if possible."
    },
    "trans_sftp": {
        "title": "SFTP (Secure)",
        "code": "sftp [user]@[remote_host]",
        "desc": "Securely transfer between local and remote hosts using SFTP.",
        "example": "sftp root@164.90.122.55"
    },

    # 9. Compression
    "zip_tar": {
        "title": "Tar (Zip)",
        "code": "tar -cvf archive.tar [folder] (Compress)\ntar -xvf archive.tar (Extract)",
        "desc": "Standard Linux compression tool[cite: 304, 305].",
        "example": "Always compress trajectory files before downloading."
    },

    # 10. Disk Usage
    "disk_space": {
        "title": "Disk Space",
        "code": "df -h",
        "desc": "Shows total disk space usage on all partitions[cite: 198].",
        "example": "Check this if you get 'No space left on device'."
    },
    "disk_folder": {
        "title": "Folder Size",
        "code": "du -sh [directory]",
        "desc": "Shows the size of a specific folder[cite: 199].",
        "example": "du -sh simulation_data/"
    },

    # 11. Processes
    "proc_top": {
        "title": "Monitor (Top)",
        "code": "htop\ntop",
        "desc": "Real-time view of running processes and CPU usage[cite: 60].",
        "example": "Use to see if GROMACS is actually running."
    },
    "proc_kill": {
        "title": "Kill Process",
        "code": "kill -9 [PID]",
        "desc": "Forces a process to stop immediately using its ID[cite: 63].",
        "example": "Use 'top' to find the PID first."
    },
    "proc_bg": {
        "title": "Background",
        "code": "Ctrl+Z (Pause)\nbg (Send to background)\njobs (List)",
        "desc": "Manages background jobs[cite: 25, 42].",
        "example": "Useful if you forgot to run with 'screen'."
    },

    # 12. SSH
    "ssh_conn": {
        "title": "SSH Connect",
        "code": "ssh user@host",
        "desc": "Connects to a remote server securely[cite: 167].",
        "example": "ssh root@164.90.122.55"
    },

    # 13. Network
    "net_ip": {
        "title": "IP Address",
        "code": "ip addr show\ncurl ifconfig.me",
        "desc": "Shows local and public IP addresses[cite: 258].",
        "example": "Needed to configure firewalls or SSH."
    },
    "net_ping": {
        "title": "Ping",
        "code": "ping google.com",
        "desc": "Checks internet connectivity[cite: 261].",
        "example": "Use Ctrl+C to stop pinging."
    },

    # 14. Shortcuts
    "keys_ctrl": {
        "title": "Shortcuts",
        "code": "Ctrl+C: Stop Process\nCtrl+L: Clear Screen\nCtrl+A: Start of line",
        "desc": "Essential terminal keyboard shortcuts[cite: 11, 75].",
        "example": "Ctrl+C is the emergency stop button."
    },

    # 15. Variables
    "var_env": {
        "title": "Variables",
        "code": "export NAME='Value'\necho $NAME",
        "desc": "Sets and displays environment variables[cite: 476, 484].",
        "example": "export GMX_MAXBACKUP=-1 (Disables GROMACS backups)."
    },

    # 16. Packages (Ubuntu/Debian)
    "pkg_apt": {
        "title": "Apt Install",
        "code": "sudo apt update\nsudo apt install [package]",
        "desc": "Updates repositories and installs software[cite: 390, 391].",
        "example": "sudo apt install grace"
    },

    # 17. History
    "hist_cmd": {
        "title": "History",
        "code": "history",
        "desc": "Shows list of previously executed commands[cite: 373].",
        "example": "history | grep mdrun (Find previous run commands)."
    },

    # 18. Editors
    "edit_nano": {
        "title": "Nano",
        "code": "nano [filename]",
        "desc": "Simple terminal text editor[cite: 161].",
        "example": "Ctrl+O to save, Ctrl+X to exit."
    }
}