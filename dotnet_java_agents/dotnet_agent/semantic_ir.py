class SemanticIR:
    def __init__(self):
        self.dotnet_summary = None
        self.architecture = None
        self.java_code = None
        self.tests = None
        self.confidence = None

    def to_dict(self):
        return self.__dict__
