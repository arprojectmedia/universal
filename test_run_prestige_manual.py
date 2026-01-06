from controller import UniversalController

if __name__ == "__main__":
    controller = UniversalController()
    options = {
        "project_path": "demo_project",
        "mode": "prestige",
        "location": {
            "address": "Tour Eiffel, Paris"
        },
        "output": {
            "duration_sec": 10,
            "fps": 30,
            "resolution": "4k",
            "aspect_ratio": "16:9",
            "format": "mp4"
        }
    }
    try:
        result = controller.run_prestige("demo_project", options)
        print(result)
    except Exception as e:
        print(e)
