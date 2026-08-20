"""PyTorch definition of the fully connected binary neural network."""

import torch
from torch import nn
from torch.nn import functional as functional


class BinarizeSTE(torch.autograd.Function):
    """Sign binarization with a clipped straight-through gradient."""

    @staticmethod
    def forward(ctx, tensor: torch.Tensor) -> torch.Tensor:
        ctx.save_for_backward(tensor)
        # A zero dot product maps to -1, matching RTL's strict majority test.
        return torch.where(tensor > 0, torch.ones_like(tensor), -torch.ones_like(tensor))

    @staticmethod
    def backward(ctx, gradient: torch.Tensor) -> torch.Tensor:
        (tensor,) = ctx.saved_tensors
        result = gradient.clone()
        result[tensor.abs() > 1.0] = 0
        return result


def binarize(tensor: torch.Tensor) -> torch.Tensor:
    return BinarizeSTE.apply(tensor)


class BinarizedLinear(nn.Module):
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        self.weight = nn.Parameter(torch.empty(out_features, in_features))
        nn.init.xavier_uniform_(self.weight)

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        return functional.linear(binarize(inputs), binarize(self.weight))


class EdgeInspectBNN(nn.Module):
    """1024 -> 1024 -> 256 -> 7 BNN matching the RTL dimensions.

    Batch normalization is optional because the present RTL uses fixed majority
    thresholds. If enabled for experiments, fold its parameters into hardware
    thresholds before expecting bit-exact software/hardware agreement.
    """

    def __init__(self, num_classes: int = 7, use_batch_norm: bool = False):
        super().__init__()
        self.fc1 = BinarizedLinear(1024, 1024)
        self.fc2 = BinarizedLinear(1024, 256)
        self.fc3 = BinarizedLinear(256, num_classes)
        self.bn1 = nn.BatchNorm1d(1024) if use_batch_norm else nn.Identity()
        self.bn2 = nn.BatchNorm1d(256) if use_batch_norm else nn.Identity()
        self.bn3 = nn.BatchNorm1d(num_classes) if use_batch_norm else nn.Identity()
        self.use_batch_norm = use_batch_norm

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        hidden_1 = binarize(self.bn1(self.fc1(inputs)))
        hidden_2 = binarize(self.bn2(self.fc2(hidden_1)))
        return self.bn3(self.fc3(hidden_2))
