import java.util.*;

/** All lists of length 0 to 5 over a few small values and over a few large values. */
class Probe {
    public static void main(String[] args) {
        int[][] alphabets = {{0, 1, 2}, {5, 127, 128, 1000}};
        for (int[] alphabet : alphabets) {
            for (int length = 0; length <= 5; length++) {
                build(alphabet, new ArrayList<>(), length);
            }
        }
    }

    static void build(int[] alphabet, List<Integer> list, int missing) {
        if (missing == 0) {
            Harness.show(() -> new Solution().isSorted(new ArrayList<>(list)), list);
            return;
        }
        for (int value : alphabet) {
            list.add(value);        // boxed again each time, like Arrays.asList(1000, 1000)
            build(alphabet, list, missing - 1);
            list.remove(list.size() - 1);
        }
    }
}
