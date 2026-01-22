from backend.nexus.contexts.alexandria.domain.services.nexus_epub import NexusEpub
import os

def forge_linux_handbook():
    output_dir = "backend/media/books"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print("[FORGE] Initiating 'Grimoire of Tux' sequence...")
    
    scribe = NexusEpub(
        title="Grimoire of Tux: Essential linux Commands", 
        author="Nexus Archives",
        language="en"
    )

    # --- Content Generation ---

    # Intro
    scribe.add_chapter("Initialization", """
    <p>Welcome, Operative.</p>
    <p>This artifact contains the fundamental incantations for navigating the UNIX underworld. Mastery of the shell is mastery of the machine.</p>
    <p><i>"In the beginning, there was the Command Line."</i></p>
    """, is_html=True)

    # File System
    scribe.add_chapter("Navigation & Filesystem", """
    <h3>Navigation</h3>
    <p>To move is to survive.</p>
    <ul>
        <li><b>pwd</b>: Print Working Directory. Where do you stand?</li>
        <li><b>ls -la</b>: List all files, including the hidden ones. See the unseen.</li>
        <li><b>cd [path]</b>: Change Dimension. Transport yourself.</li>
    </ul>

    <h3>Manipulation</h3>
    <ul>
        <li><b>cp [source] [dest]</b>: Clone an object.</li>
        <li><b>mv [source] [dest]</b>: Teleport or rename an object.</li>
        <li><b>rm -rf [target]</b>: The Void. Delete without mercy. Use with caution.</li>
    </ul>
    """, is_html=True)

    # Permissions
    scribe.add_chapter("Permissions & Control", """
    <p>Who watches the watchers? You do.</p>
    <pre>
    chmod 777 script.sh  # Chaos Mode (Read/Write/Execute for everyone)
    chmod +x tool.py     # Weaponize (Make executable)
    chown user:group file # Reassign loyalty
    </pre>
    <p><b>sudo</b>: The incantation of absolute power. "SuperUser Do".</p>
    """, is_html=True)

    # Networking
    scribe.add_chapter("Network & Recon", """
    <p>The wires sing with data. Listen to them.</p>
    <ul>
        <li><b>ip a</b>: Identify your digital fingerprint.</li>
        <li><b>ping [target]</b>: Sonar pulse. Is the target alive?</li>
        <li><b>netstat -tuln</b>: List listening ports. Who is listening?</li>
        <li><b>ssh user@host</b>: Project your consciousness to another machine.</li>
    </ul>
    """, is_html=True)

    # --- Compilation ---
    output_path = os.path.join(output_dir, "linux_handbook.epub")
    scribe.compile(output_path)
    
    if os.path.exists(output_path):
        print(f"[SUCCESS] Artifact created: {output_path}")
        print(f"[INFO] Size: {os.path.getsize(output_path)} bytes")
    else:
        print("[ERROR] Forge failed.")

if __name__ == "__main__":
    forge_linux_handbook()
