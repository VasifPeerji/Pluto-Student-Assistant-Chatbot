from kivy.app import App
from kivy.uix.scatter import Scatter
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import Line, Color
from kivy.properties import StringProperty, BooleanProperty


class MindMapNode(Scatter):
    text = StringProperty("New Node")
    is_root = BooleanProperty(False)

    def __init__(self, text="New Node", parent_node=None, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.parent_node = parent_node
        self.size_hint = (None, None)
        self.size = (120, 50)

        self.is_root = parent_node is None

        # Create the background color
        with self.canvas.before:
            Color(0.2, 0.6, 1, 1) if self.is_root else Color(0.8, 0.8, 0.8, 1)

        # Add text label (will be defined in KV)
        self.add_widget(Label(text=self.text, color=(1, 1, 1, 1), size_hint=(None, None)))

        # Create a button for adding subnodes
        self.add_button = Button(text="+", size_hint=(None, None), size=(30, 30))
        self.add_button.bind(on_release=self.add_subnode)
        self.add_widget(self.add_button)

        self.lines = []

        # Update lines when moved
        self.bind(pos=self.update_lines)
        if parent_node:
            parent_node.bind(pos=self.update_lines)

    def update_lines(self, *args):
        if not self.parent_node or not self.parent:
            return

        # Clear existing lines
        for line in self.lines:
            if line in self.parent.canvas.children:
                self.parent.canvas.remove(line)
        self.lines.clear()

        # Draw new connection
        with self.parent.canvas:
            Color(1, 1, 1, 1)
            line = Line(points=[self.center_x, self.center_y,
                                self.parent_node.center_x, self.parent_node.center_y], width=2)
            self.lines.append(line)

    def add_subnode(self, *args):
        if not self.parent:
            print("No parent found for this node.")
            return

        new_node = MindMapNode(text="Subnode", parent_node=self) 
        new_node.pos = (self.x + 150, self.y - 50)  
        self.parent.add_widget(new_node) 
        
        new_node.update_lines()  

class MindMapCanvas(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Define root node correctly
        self.root_node = MindMapNode(text="Main Topic", parent_node=None)  
        self.root_node.pos = (300, 300)
        
        # Add the root node to the canvas
        self.add_widget(self.root_node)


class MindMapApp(App):
    def build(self):
        return MindMapCanvas()


if __name__ == "__main__":
    MindMapApp().run()
