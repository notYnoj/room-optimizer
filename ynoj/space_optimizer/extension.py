# The Space Optimizer window. on_startup builds it, on_shutdown cleans it up.
#
# TODO(milestone 1): the IExt class; load the dorm profile; shared state (space, layout).
# TODO(milestone 1): a window with one collapsible section per step, each built by its file in ui/.
import omni.ext
import omni.ui as ui
import omni.usd
from spaceopt.io.space_json import load_space
from .usd_bridge import build_stage
from pathlib import Path
ROOT = Path(__file__).parent.parent.parent # extension.py -> space_optimizer -> ynoj -> the repo folder
ROOM = ROOT / "projects" / "example_dorm" 

class Extension(omni.ext.IExt):
    def build_example(self):
        stage = omni.usd.get_context().get_stage()
        space, layout = load_space(ROOM / "room.json")
        build_stage(stage, space, layout, ROOM)

    def on_startup(self, ext_id):
        self._window = ui.Window(f"{ext_id}", width = 300, height = 150)
        with self._window.frame:
            with ui.VStack():
                ui.Button("Build Example Room",  clicked_fn=lambda: self.build_example())

    def on_shutdown(self):
        if self._window:
            self._window.destroy()
        self._window = None