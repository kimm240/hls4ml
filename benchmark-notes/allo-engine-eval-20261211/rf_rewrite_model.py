import torch
from torch import nn

class Residual2(nn.Module):

    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(8, 8, (1, 3), padding=(0, 1))
        self.conv2 = nn.Conv2d(8, 8, (1, 3), padding=(0, 1))
        self.relu = nn.ReLU()

    def forward(self, x):
        return self.relu(self.conv2(self.relu(self.conv1(x))) + x)

class Net2(nn.Module):

    def __init__(self):
        super().__init__()
        self.head = nn.Conv2d(2, 8, (1, 3), padding=(0, 1))
        self.res1 = Residual2()
        self.res2 = Residual2()
        self.pool = nn.AvgPool2d((1, 128))
        self.fc = nn.Linear(8, 11)
        self.relu = nn.ReLU()

    def forward(self, x):
        x = self.relu(self.head(x))
        x = self.res1(x)
        x = self.res2(x)
        x = self.pool(x)
        x = x.reshape(1, 8)
        return self.fc(x)
