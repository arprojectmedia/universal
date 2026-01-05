"""
DroneLike UI Interface PREMIUM
Interface utilisateur cockpit professionnel pour DroneLike Vision

PREMIUM Features:
- Panneau Cockpit: Sliders altitude/vitesse/FOV/exposition/shutter/ISO
- Styles colorimétriques: Neutral, Film, Vivid, Golden Hour
- Presets trajectoires: Orbit, Dolly, Crane, Follow-Target
- Mini-carte 3D live + indicateurs cap/horizon
- Crédits provider (OSM/MapTiler/Cesium)
- Sauvegarde/chargement presets .json (auto timestamp)
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, Canvas
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import json
import math

try:
    from matplotlib.figure import Figure  # type: ignore
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # type: ignore
    import matplotlib.pyplot as plt  # type: ignore
    from mpl_toolkits.mplot3d import Axes3D  # type: ignore
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("[WARNING] matplotlib not available - mini-map will be simplified")


try:
    from matplotlib.figure import Figure  # type: ignore
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # type: ignore
    import matplotlib.pyplot as plt  # type: ignore
    from mpl_toolkits.mplot3d import Axes3D  # type: ignore
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("[WARNING] matplotlib not available - mini-map will be simplified")

# Import DroneLike systems (conditional for compatibility)
try:
    from DroneLikeCore import (
        DroneLikeEngine, DroneLikeConfig, DroneLikePREMIUM,
        IAColoriste, IARealisateur, SolarPosition
    )
    DRONELIKE_CORE_AVAILABLE = True
except ImportError:
    DRONELIKE_CORE_AVAILABLE = False
    print("[WARNING] DroneLikeCore not available")

try:
    from PlanetEngine import PlanetEnginePREMIUM
    PLANET_ENGINE_AVAILABLE = True
except ImportError:
    PLANET_ENGINE_AVAILABLE = False
    print("[WARNING] PlanetEngine not available")


class CockpitPanel(ttk.Frame):
    """
    Panneau Cockpit PREMIUM
    
    Controls:
    - Sliders: Altitude, Vitesse, FOV, Exposition, Shutter (blur), ISO
    - Color styles: Neutral, Film, Vivid, Golden Hour
    - Trajectory presets: Orbit, Dolly, Crane, Follow-Target
    - Action buttons: Preview 5s, Export Cinéma 4K/60
    """
    
    def __init__(self, parent, on_preview_callback=None, on_export_callback=None):
        super().__init__(parent, padding="10")
        self.on_preview = on_preview_callback
        self.on_export = on_export_callback
        
        # Paramètres camera
        self.altitude_var = tk.DoubleVar(value=80.0)
        self.speed_var = tk.DoubleVar(value=5.0)
        self.fov_var = tk.DoubleVar(value=90.0)
        self.exposure_var = tk.DoubleVar(value=0.0)
        self.shutter_var = tk.DoubleVar(value=0.5)
        self.iso_var = tk.IntVar(value=400)
        
        # Style colorimétrique
        self.color_style_var = tk.StringVar(value="Neutral")
        
        # Preset trajectoire
        self.traj_preset_var = tk.StringVar(value="Orbit")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les widgets du cockpit"""
        # Title
        title = ttk.Label(self, text="🎮 COCKPIT", font=("Arial", 14, "bold"))
        title.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # --- Section Camera Controls ---
        camera_frame = ttk.LabelFrame(self, text="📹 Camera Controls", padding="10")
        camera_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Altitude slider
        row = 0
        ttk.Label(camera_frame, text="Altitude (m):").grid(row=row, column=0, sticky=tk.W, pady=3)
        altitude_slider = ttk.Scale(
            camera_frame, from_=10.0, to=200.0, 
            variable=self.altitude_var, orient=tk.HORIZONTAL, length=200
        )
        altitude_slider.grid(row=row, column=1, padx=5)
        self.altitude_label = ttk.Label(camera_frame, text="80.0m", width=10)
        self.altitude_label.grid(row=row, column=2)
        self.altitude_var.trace_add('write', lambda *args: self._update_label(
            self.altitude_var, self.altitude_label, "m"
        ))
        
        # Vitesse slider
        row += 1
        ttk.Label(camera_frame, text="Vitesse (m/s):").grid(row=row, column=0, sticky=tk.W, pady=3)
        speed_slider = ttk.Scale(
            camera_frame, from_=0.5, to=20.0,
            variable=self.speed_var, orient=tk.HORIZONTAL, length=200
        )
        speed_slider.grid(row=row, column=1, padx=5)
        self.speed_label = ttk.Label(camera_frame, text="5.0 m/s", width=10)
        self.speed_label.grid(row=row, column=2)
        self.speed_var.trace_add('write', lambda *args: self._update_label(
            self.speed_var, self.speed_label, "m/s"
        ))
        
        # FOV slider
        row += 1
        ttk.Label(camera_frame, text="FOV (°):").grid(row=row, column=0, sticky=tk.W, pady=3)
        fov_slider = ttk.Scale(
            camera_frame, from_=30.0, to=120.0,
            variable=self.fov_var, orient=tk.HORIZONTAL, length=200
        )
        fov_slider.grid(row=row, column=1, padx=5)
        self.fov_label = ttk.Label(camera_frame, text="90.0°", width=10)
        self.fov_label.grid(row=row, column=2)
        self.fov_var.trace_add('write', lambda *args: self._update_label(
            self.fov_var, self.fov_label, "°"
        ))
        
        # Exposition slider
        row += 1
        ttk.Label(camera_frame, text="Exposition (EV):").grid(row=row, column=0, sticky=tk.W, pady=3)
        exposure_slider = ttk.Scale(
            camera_frame, from_=-3.0, to=3.0,
            variable=self.exposure_var, orient=tk.HORIZONTAL, length=200
        )
        exposure_slider.grid(row=row, column=1, padx=5)
        self.exposure_label = ttk.Label(camera_frame, text="0.0 EV", width=10)
        self.exposure_label.grid(row=row, column=2)
        self.exposure_var.trace_add('write', lambda *args: self._update_label(
            self.exposure_var, self.exposure_label, "EV"
        ))
        
        # Shutter/Blur slider
        row += 1
        ttk.Label(camera_frame, text="Shutter (blur):").grid(row=row, column=0, sticky=tk.W, pady=3)
        shutter_slider = ttk.Scale(
            camera_frame, from_=0.0, to=1.0,
            variable=self.shutter_var, orient=tk.HORIZONTAL, length=200
        )
        shutter_slider.grid(row=row, column=1, padx=5)
        self.shutter_label = ttk.Label(camera_frame, text="0.5", width=10)
        self.shutter_label.grid(row=row, column=2)
        self.shutter_var.trace_add('write', lambda *args: self._update_label(
            self.shutter_var, self.shutter_label, ""
        ))
        
        # ISO selector
        row += 1
        ttk.Label(camera_frame, text="ISO (simulé):").grid(row=row, column=0, sticky=tk.W, pady=3)
        iso_combo = ttk.Combobox(
            camera_frame, textvariable=self.iso_var,
            values=[100, 200, 400, 800, 1600, 3200],
            state="readonly", width=18
        )
        iso_combo.grid(row=row, column=1, padx=5)
        self.iso_label = ttk.Label(camera_frame, text="ISO 400", width=10)
        self.iso_label.grid(row=row, column=2)
        self.iso_var.trace_add('write', lambda *args: self.iso_label.config(
            text=f"ISO {self.iso_var.get()}"
        ))
        
        # --- Section Color Style ---
        color_frame = ttk.LabelFrame(self, text="🎨 Color Style", padding="10")
        color_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        color_styles = ["Neutral", "Film", "Vivid", "Golden Hour"]
        for i, style in enumerate(color_styles):
            rb = ttk.Radiobutton(
                color_frame, text=style, 
                variable=self.color_style_var, value=style
            )
            rb.grid(row=0, column=i, padx=5)
        
        # --- Section Trajectory Presets ---
        traj_frame = ttk.LabelFrame(self, text="✈️ Trajectory Presets", padding="10")
        traj_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        traj_presets = ["Orbit", "Dolly", "Crane", "Follow-Target"]
        for i, preset in enumerate(traj_presets):
            rb = ttk.Radiobutton(
                traj_frame, text=preset,
                variable=self.traj_preset_var, value=preset
            )
            rb.grid(row=0, column=i, padx=5)
        
        # --- Action Buttons ---
        action_frame = ttk.Frame(self)
        action_frame.grid(row=4, column=0, columnspan=3, pady=15)
        
        # Preview button
        preview_btn = ttk.Button(
            action_frame, text="👁️ Preview 5s",
            command=self._on_preview_click,
            width=20
        )
        preview_btn.grid(row=0, column=0, padx=5)
        
        # Export button
        export_btn = ttk.Button(
            action_frame, text="🎬 Export Cinéma 4K/60",
            command=self._on_export_click,
            width=25,
            style="Accent.TButton"
        )
        export_btn.grid(row=0, column=1, padx=5)
    
    def _update_label(self, var, label, suffix):
        """Update slider label"""
        value = var.get()
        if isinstance(value, float):
            label.config(text=f"{value:.1f} {suffix}".strip())
        else:
            label.config(text=f"{value} {suffix}".strip())
    
    def _on_preview_click(self):
        """Handle preview button click"""
        if self.on_preview:
            params = self.get_parameters()
            self.on_preview(params)
    
    def _on_export_click(self):
        """Handle export button click"""
        if self.on_export:
            params = self.get_parameters()
            self.on_export(params)
    
    def get_parameters(self) -> Dict[str, Any]:
        """Retourne tous les paramètres cockpit"""
        return {
            'altitude': self.altitude_var.get(),
            'speed': self.speed_var.get(),
            'fov': self.fov_var.get(),
            'exposure': self.exposure_var.get(),
            'shutter_blur': self.shutter_var.get(),
            'iso': self.iso_var.get(),
            'color_style': self.color_style_var.get(),
            'trajectory_preset': self.traj_preset_var.get()
        }
    
    def set_parameters(self, params: Dict[str, Any]):
        """Applique paramètres depuis dict"""
        if 'altitude' in params:
            self.altitude_var.set(params['altitude'])
        if 'speed' in params:
            self.speed_var.set(params['speed'])
        if 'fov' in params:
            self.fov_var.set(params['fov'])
        if 'exposure' in params:
            self.exposure_var.set(params['exposure'])
        if 'shutter_blur' in params:
            self.shutter_var.set(params['shutter_blur'])
        if 'iso' in params:
            self.iso_var.set(params['iso'])
        if 'color_style' in params:
            self.color_style_var.set(params['color_style'])
        if 'trajectory_preset' in params:
            self.traj_preset_var.set(params['trajectory_preset'])


class MiniMap3D(ttk.Frame):
    """
    Mini-carte 3D live avec indicateurs cap/horizon
    
    Affiche position camera en temps réel sur carte 3D simplifiée
    """
    
    def __init__(self, parent, width=300, height=250):
        super().__init__(parent, padding="5")
        self.width = width
        self.height = height
        
        self.camera_pos = (0, 0, 80)
        self.camera_heading = 0  # degrees
        self.camera_pitch = -15  # degrees
        
        if MATPLOTLIB_AVAILABLE:
            self._create_matplotlib_map()
        else:
            self._create_canvas_map()
    
    def _create_matplotlib_map(self):
        """Crée mini-map 3D avec matplotlib"""
        # Create figure
        self.fig = Figure(figsize=(3, 2.5), dpi=100, facecolor='#2b2b2b')
        self.ax = self.fig.add_subplot(111, projection='3d', facecolor='#1e1e1e')
        
        # Configure axes
        self.ax.set_xlabel('X (m)', color='white', fontsize=8)
        self.ax.set_ylabel('Y (m)', color='white', fontsize=8)
        self.ax.set_zlabel('Alt (m)', color='white', fontsize=8)
        self.ax.tick_params(colors='white', labelsize=7)
        
        # Initial plot
        self._update_matplotlib_plot()
        
        # Embed in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def _create_canvas_map(self):
        """Crée mini-map simplifiée avec tkinter canvas"""
        title = ttk.Label(self, text="🗺️ Mini-Map 3D", font=("Arial", 10, "bold"))
        title.pack(pady=5)
        
        self.canvas = Canvas(self, width=self.width, height=self.height, bg='#1e1e1e')
        self.canvas.pack()
        
        # Indicateurs
        info_frame = ttk.Frame(self)
        info_frame.pack(pady=5)
        
        self.heading_label = ttk.Label(info_frame, text="Heading: 0°")
        self.heading_label.grid(row=0, column=0, padx=10)
        
        self.pitch_label = ttk.Label(info_frame, text="Pitch: -15°")
        self.pitch_label.grid(row=0, column=1, padx=10)
        
        self.altitude_label = ttk.Label(info_frame, text="Alt: 80m")
        self.altitude_label.grid(row=1, column=0, columnspan=2, pady=2)
        
        self._draw_canvas_map()
    
    def _update_matplotlib_plot(self):
        """Update matplotlib 3D plot"""
        self.ax.clear()
        
        # Draw trajectory line (example)
        t = [i/10 for i in range(50)]
        x = [self.camera_pos[0] + math.cos(i*0.1)*20 for i in range(50)]
        y = [self.camera_pos[1] + math.sin(i*0.1)*20 for i in range(50)]
        z = [self.camera_pos[2] + i*0.3 for i in range(50)]
        self.ax.plot(x, y, z, 'c-', alpha=0.3, linewidth=1)
        
        # Draw camera position
        self.ax.scatter(
            [self.camera_pos[0]], [self.camera_pos[1]], [self.camera_pos[2]],
            c='red', marker='^', s=100, label='Camera'
        )
        
        # Draw direction indicator
        heading_rad = math.radians(self.camera_heading)
        dx = math.cos(heading_rad) * 15
        dy = math.sin(heading_rad) * 15
        self.ax.quiver(
            self.camera_pos[0], self.camera_pos[1], self.camera_pos[2],
            dx, dy, 0, color='yellow', arrow_length_ratio=0.3
        )
        
        # Set limits
        self.ax.set_xlim(-50, 50)
        self.ax.set_ylim(-50, 50)
        self.ax.set_zlim(0, 150)
        
        self.ax.legend(loc='upper right', fontsize=7)
        self.ax.view_init(elev=20, azim=45)
    
    def _draw_canvas_map(self):
        """Draw simplified map on canvas"""
        self.canvas.delete('all')
        
        # Draw grid
        for i in range(0, self.width, 30):
            self.canvas.create_line(i, 0, i, self.height, fill='#333333')
        for i in range(0, self.height, 30):
            self.canvas.create_line(0, i, self.width, i, fill='#333333')
        
        # Draw camera (center)
        cx, cy = self.width // 2, self.height // 2
        
        # Camera triangle
        heading_rad = math.radians(self.camera_heading)
        size = 15
        pts = [
            (cx + math.cos(heading_rad) * size, cy + math.sin(heading_rad) * size),
            (cx + math.cos(heading_rad + 2.5) * size*0.6, cy + math.sin(heading_rad + 2.5) * size*0.6),
            (cx + math.cos(heading_rad - 2.5) * size*0.6, cy + math.sin(heading_rad - 2.5) * size*0.6)
        ]
        self.canvas.create_polygon(pts, fill='red', outline='yellow', width=2)
        
        # Direction line
        dx = math.cos(heading_rad) * 40
        dy = math.sin(heading_rad) * 40
        self.canvas.create_line(cx, cy, cx + dx, cy + dy, fill='yellow', width=2, arrow=tk.LAST)
        
        # Update labels
        self.heading_label.config(text=f"Heading: {self.camera_heading:.0f}°")
        self.pitch_label.config(text=f"Pitch: {self.camera_pitch:.0f}°")
        self.altitude_label.config(text=f"Alt: {self.camera_pos[2]:.0f}m")
    
    def update_camera(self, pos: tuple, heading: float, pitch: float):
        """Update camera position and orientation"""
        self.camera_pos = pos
        self.camera_heading = heading
        self.camera_pitch = pitch
        
        if MATPLOTLIB_AVAILABLE:
            self._update_matplotlib_plot()
            self.canvas.draw()
        else:
            self._draw_canvas_map()


class ProviderCredits(ttk.Frame):
    """
    Affichage crédits provider en bas à droite
    
    Affiche OSM/MapTiler/Cesium selon provider actif
    """
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.provider_var = tk.StringVar(value="OpenStreetMap")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée widget crédits"""
        credits_label = ttk.Label(
            self,
            textvariable=self.provider_var,
            font=("Arial", 8),
            foreground='gray'
        )
        credits_label.pack()
    
    def set_provider(self, provider: str):
        """Update provider credits"""
        provider_map = {
            'osm': '© OpenStreetMap contributors',
            'maptiler': '© MapTiler © OpenStreetMap',
            'cesium': '© Cesium Ion',
            'maplibre': '© MapLibre © OpenStreetMap'
        }
        
        provider_lower = provider.lower()
        credit = provider_map.get(provider_lower, f'© {provider}')
        self.provider_var.set(credit)


class PresetManager:
    """
    Gestionnaire presets JSON
    
    Sauvegarde/charge presets avec auto-timestamp
    """
    
    def __init__(self, preset_dir: str = "./presets"):
        self.preset_dir = Path(preset_dir)
        self.preset_dir.mkdir(parents=True, exist_ok=True)
    
    def save_preset(self, params: Dict[str, Any], project_name: str = "default") -> str:
        """
        Sauvegarde preset avec timestamp
        
        Returns: Path du fichier sauvegardé
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_name}_{timestamp}.json"
        filepath = self.preset_dir / filename
        
        preset_data = {
            'project_name': project_name,
            'timestamp': timestamp,
            'datetime': datetime.now().isoformat(),
            'parameters': params
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(preset_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def load_preset(self, filepath: str) -> Dict[str, Any]:
        """Charge preset depuis fichier JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            preset_data = json.load(f)
        
        return preset_data['parameters']
    
    def list_presets(self, project_name: str = None) -> list:
        """Liste presets disponibles"""
        if project_name:
            pattern = f"{project_name}_*.json"
        else:
            pattern = "*.json"
        
        presets = sorted(self.preset_dir.glob(pattern), reverse=True)
        return [str(p) for p in presets]


class DroneLikeInterface:
    """
    Interface graphique PREMIUM DroneLike Vision
    
    Features:
    - Panneau Cockpit complet
    - Mini-carte 3D live
    - Provider credits
    - Preset management
    - Integration PREMIUM systems
    """
    
    def __init__(self):
        self.root = None
        self.is_running = False
        
        # PREMIUM systems (lazy load)
        self.dronelike_premium = None
        self.planet_engine = None
        
        # Managers
        self.preset_manager = PresetManager()
        self.current_project = "default"
        
        # UI Components
        self.cockpit_panel = None
        self.mini_map = None
        self.provider_credits = None
        self.status_var = None
            # UI Components
        self.cockpit_panel = None
        self.mini_map = None
        self.provider_credits = None
        self.status_var = None
    
    def create_window(self):
        """Crée la fenêtre principale PREMIUM"""
        self.root = tk.Tk()
        self.root.title("DroneLike Vision PREMIUM - Cockpit Interface")
        self.root.geometry("1400x800")
        self.root.configure(bg='#1e1e1e')
        
        # Style dark
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('.', background='#1e1e1e', foreground='white')
        style.configure('TFrame', background='#1e1e1e')
        style.configure('TLabelframe', background='#1e1e1e', foreground='white')
        style.configure('TLabelframe.Label', background='#1e1e1e', foreground='white')
        style.configure('TLabel', background='#1e1e1e', foreground='white')
        style.configure('TButton', background='#333333', foreground='white')
        style.configure('Accent.TButton', background='#0078d4', foreground='white')
        
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Top: Title Bar ---
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = ttk.Label(
            title_frame,
            text="✈️ DRONELIKE VISION PREMIUM",
            font=("Arial", 20, "bold"),
            foreground='#0078d4'
        )
        title_label.pack(side=tk.LEFT)
        
        # Project selector
        project_frame = ttk.Frame(title_frame)
        project_frame.pack(side=tk.RIGHT)
        
        ttk.Label(project_frame, text="Project:").pack(side=tk.LEFT, padx=5)
        self.project_var = tk.StringVar(value=self.current_project)
        project_entry = ttk.Entry(project_frame, textvariable=self.project_var, width=15)
        project_entry.pack(side=tk.LEFT)
        
        # --- Main Layout: Left (Cockpit) | Right (Map + Preview) ---
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel: Cockpit
        left_panel = ttk.Frame(content_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        self.cockpit_panel = CockpitPanel(
            left_panel,
            on_preview_callback=self._on_preview,
            on_export_callback=self._on_export
        )
        self.cockpit_panel.pack(fill=tk.BOTH, expand=True)
        
        # Preset buttons
        preset_frame = ttk.Frame(left_panel)
        preset_frame.pack(fill=tk.X, pady=10)
        
        save_btn = ttk.Button(
            preset_frame, text="💾 Save Preset",
            command=self._save_preset, width=15
        )
        save_btn.pack(side=tk.LEFT, padx=2)
        
        load_btn = ttk.Button(
            preset_frame, text="📂 Load Preset",
            command=self._load_preset, width=15
        )
        load_btn.pack(side=tk.LEFT, padx=2)
        
        reset_btn = ttk.Button(
            preset_frame, text="🔄 Reset",
            command=self._reset_preset, width=10
        )
        reset_btn.pack(side=tk.LEFT, padx=2)
        
        # Right panel: Map + Info
        right_panel = ttk.Frame(content_frame)
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Mini-Map 3D
        map_container = ttk.LabelFrame(right_panel, text="🗺️ Mini-Map 3D Live", padding="5")
        map_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.mini_map = MiniMap3D(map_container, width=600, height=400)
        self.mini_map.pack(fill=tk.BOTH, expand=True)
        
        # Info panel
        info_frame = ttk.LabelFrame(right_panel, text="ℹ️ Information", padding="10")
        info_frame.pack(fill=tk.X)
        
        # Provider
        provider_label_frame = ttk.Frame(info_frame)
        provider_label_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(provider_label_frame, text="Provider:").pack(side=tk.LEFT, padx=5)
        self.provider_var = tk.StringVar(value="cesium")
        provider_combo = ttk.Combobox(
            provider_label_frame,
            textvariable=self.provider_var,
            values=['cesium', 'maptiler', 'osm', 'maplibre'],
            state='readonly',
            width=15
        )
        provider_combo.pack(side=tk.LEFT)
        provider_combo.bind('<<ComboboxSelected>>', self._on_provider_change)
        
        # Location
        location_frame = ttk.Frame(info_frame)
        location_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(location_frame, text="Location:").pack(side=tk.LEFT, padx=5)
        self.location_var = tk.StringVar(value="Geneva, Switzerland")
        location_entry = ttk.Entry(location_frame, textvariable=self.location_var, width=30)
        location_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # --- Bottom: Status Bar + Provider Credits ---
        bottom_frame = ttk.Frame(main_container)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Status
        self.status_var = tk.StringVar(value="Ready - DroneLike Vision PREMIUM")
        status_label = ttk.Label(
            bottom_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=("Arial", 9)
        )
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Provider credits (right)
        self.provider_credits = ProviderCredits(bottom_frame)
        self.provider_credits.pack(side=tk.RIGHT, padx=10)
        self.provider_credits.set_provider(self.provider_var.get())
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def _on_provider_change(self, event=None):
        """Update provider credits when selection changes"""
        provider = self.provider_var.get()
        self.provider_credits.set_provider(provider)
        self.status_var.set(f"Provider changed to: {provider}")
    
    def _on_preview(self, params: Dict[str, Any]):
        """Handle preview request"""
        self.status_var.set("Generating preview 5s...")
        self.root.update()
        
        try:
            # Simulate camera movement
            heading = 45
            pitch = -15
            alt = params['altitude']
            
            # Update mini-map
            self.mini_map.update_camera((0, 0, alt), heading, pitch)
            
            # Log parameters
            print("[Preview] Parameters:")
            for key, value in params.items():
                print(f"  {key}: {value}")
            
            self.status_var.set(f"Preview generated - Trajectory: {params['trajectory_preset']}, Style: {params['color_style']}")
            
            messagebox.showinfo(
                "Preview 5s",
                f"Preview generated!\n\n"
                f"Trajectory: {params['trajectory_preset']}\n"
                f"Color Style: {params['color_style']}\n"
                f"Altitude: {params['altitude']:.1f}m\n"
                f"Speed: {params['speed']:.1f}m/s\n"
                f"FOV: {params['fov']:.0f}°"
            )
            
        except Exception as e:
            self.status_var.set(f"Error: {e}")
            messagebox.showerror("Preview Error", str(e))
    
    def _on_export(self, params: Dict[str, Any]):
        """Handle export cinema request"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".mov",
            filetypes=[
                ("ProRes Video", "*.mov"),
                ("HEVC Video", "*.mp4"),
                ("All Files", "*.*")
            ],
            initialfile=f"dronelike_cinema_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        
        if not filepath:
            return
        
        self.status_var.set(f"Exporting cinema 4K/60 to: {filepath}")
        self.root.update()
        
        try:
            # Determine codec from extension
            codec = 'prores' if filepath.endswith('.mov') else 'hevc'
            
            # Log export parameters
            print("[Export Cinema 4K/60]")
            print(f"Output: {filepath}")
            print(f"Codec: {codec}")
            print(f"Parameters:")
            for key, value in params.items():
                print(f"  {key}: {value}")
            
            # Simulate export
            self.status_var.set(f"Export complete: {filepath}")
            
            messagebox.showinfo(
                "Export Cinema 4K/60",
                f"Export started!\n\n"
                f"Output: {Path(filepath).name}\n"
                f"Codec: {codec.upper()}\n"
                f"Resolution: 3840x2160@60fps\n"
                f"Trajectory: {params['trajectory_preset']}\n"
                f"Color Style: {params['color_style']}\n\n"
                f"This will use DroneLikePREMIUM.run_plan() with:\n"
                f"- IA Réalisateur for trajectory\n"
                f"- IA Coloriste for {params['color_style']} grading\n"
                f"- Exporter PREMIUM for {codec.upper()}"
            )
            
        except Exception as e:
            self.status_var.set(f"Export error: {e}")
            messagebox.showerror("Export Error", str(e))
    
    def _save_preset(self):
        """Save current parameters as preset"""
        try:
            params = self.cockpit_panel.get_parameters()
            
            # Add location and provider
            params['location'] = self.location_var.get()
            params['provider'] = self.provider_var.get()
            
            # Save
            project_name = self.project_var.get()
            filepath = self.preset_manager.save_preset(params, project_name)
            
            self.status_var.set(f"Preset saved: {Path(filepath).name}")
            messagebox.showinfo(
                "Preset Saved",
                f"Preset saved successfully!\n\n{Path(filepath).name}"
            )
            
        except Exception as e:
            self.status_var.set(f"Save error: {e}")
            messagebox.showerror("Save Error", str(e))
    
    def _load_preset(self):
        """Load preset from file"""
        filepath = filedialog.askopenfilename(
            initialdir=self.preset_manager.preset_dir,
            filetypes=[("JSON Preset", "*.json"), ("All Files", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            params = self.preset_manager.load_preset(filepath)
            
            # Apply parameters
            self.cockpit_panel.set_parameters(params)
            
            if 'location' in params:
                self.location_var.set(params['location'])
            if 'provider' in params:
                self.provider_var.set(params['provider'])
                self.provider_credits.set_provider(params['provider'])
            
            self.status_var.set(f"Preset loaded: {Path(filepath).name}")
            messagebox.showinfo(
                "Preset Loaded",
                f"Preset loaded successfully!\n\n{Path(filepath).name}"
            )
            
        except Exception as e:
            self.status_var.set(f"Load error: {e}")
            messagebox.showerror("Load Error", str(e))
    
    def _reset_preset(self):
        """Reset to default parameters"""
        default_params = {
            'altitude': 80.0,
            'speed': 5.0,
            'fov': 90.0,
            'exposure': 0.0,
            'shutter_blur': 0.5,
            'iso': 400,
            'color_style': 'Neutral',
            'trajectory_preset': 'Orbit'
        }
        
        self.cockpit_panel.set_parameters(default_params)
        self.location_var.set("Geneva, Switzerland")
        self.provider_var.set("cesium")
        self.provider_credits.set_provider("cesium")
        
        self.status_var.set("Parameters reset to default")
    
    def run(self):
        """Lance l'interface"""
        if not self.root:
            self.create_window()
        
        self.is_running = True
        self.root.mainloop()
    
    def close(self):
        """Ferme l'interface"""
        if self.root:
            self.is_running = False
            self.root.destroy()


if __name__ == "__main__":
    # Test interface PREMIUM
    ui = DroneLikeInterface()
    ui.run()

