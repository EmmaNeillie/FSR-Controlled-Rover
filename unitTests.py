import numpy as np
from IIRfilter import IIR_Filter

def testSingleSection():
    sos = np.array([[0.1, 0.2, 0.1, 1.0, -0.3, 0.12]])

    N = 200
    x = np.zeros(N)
    x[0] = 1.0

    filt = IIR_Filter(sos)
    y = np.array([filt.do_filter(v) for v in x])
    assert abs(y[0] - sos[0,0]) < 1e-6   # y[0] = b0 / a0
    assert np.all(np.isfinite(y))
    assert np.max(np.abs(y)) < 10       


def testTwoSectionChain():
    sos = np.array([
        [0.1, 0.2, 0.1, 1.0, -0.3, 0.12],
        [0.05, 0.1, 0.05, 1.0, -0.5, 0.25],
    ])

    filt = IIR_Filter(sos)

    # Test input: pulse + small random noise
    x = np.zeros(200)
    x[0] = 1.0
    x[1:] = 0.01 * np.random.randn(199)

    # Manual cascade reference using two custom filters
    section1 = IIR_Filter(sos[:1])
    section2 = IIR_Filter(sos[1:])

    y_ref = np.zeros_like(x)

    for i, v in enumerate(x):
        y1 = section1.do_filter(v)
        y_ref[i] = section2.do_filter(y1)

    y = np.zeros_like(x)
    for i, v in enumerate(x):
        y[i] = filt.do_filter(v)

    assert np.allclose(y, y_ref, atol=1e-10), "Cascaded filter output does not match reference"

def runUnitTests():
    print("\nRunning IIR Filter Unit Tests...\n")

    try:
        testSingleSection()
        print("Test 1 passed: Single SOS section")

        testTwoSectionChain()
        print("Test 2 passed: SOS cascade")

        print("ALL UNIT TESTS PASSED")

    except AssertionError as e:
        print("\nUNIT TEST FAILED")
        print(e)

