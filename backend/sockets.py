from flask_socketio import emit

def register_socket_events(socketio):

    @socketio.on("connect")
    def on_connect():
        from routes.gps import bus_state
        emit("bus_location", bus_state)
        print("Client connected")

    @socketio.on("disconnect")
    def on_disconnect():
        print("Client disconnected")