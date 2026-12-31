import java.util.*;

/** All pairs of intervals with borders from -4 to 4, and long overlaps up to 60. */
class Probe {
    public static void main(String[] args) {
        for (int a = -4; a <= 4; a++)
            for (int b = a; b <= 4; b++)
                for (int c = -4; c <= 4; c++)
                    for (int d = c; d <= 4; d++)
                        show(a, b, c, d);
        for (int length = 1; length <= 60; length++) {
            show(0, length, 0, 100);
            show(-100, length, 0, 100);
        }
    }

    static void show(int a, int b, int c, int d) {
        List<Integer> first = Arrays.asList(a, b), second = Arrays.asList(c, d);
        Harness.show(() -> new Solution().intersection(first, second), first, second);
    }
}
