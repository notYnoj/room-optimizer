# The Space Optimizer window. on_startup builds it, on_shutdown cleans it up.
#
# TODO(milestone 1): the IExt class; load the dorm profile; shared state (space, layout).
# TODO(milestone 1): a window with one collapsible section per step, each built by its file in ui/.
import omni.ext
import omni.ui as ui
class Extension(omni.ext.IExt):
    def on_startup(self, ext_id):
        self._window = ui.Window(f"{ext_id}", width = 300, height = 150)
        with self._window.frame:
            with ui.VStack():
                ui.Button("Generate Room",  clicked_fn=lambda: func())
                pass
            pass

    def on_shutdown(self):
        pass