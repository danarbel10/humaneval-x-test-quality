/** All pairs a, b from 1 to 30. */
class Probe {
    public static void main(String[] args) {
        for (int a = 1; a <= 30; a++) {
            for (int b = 1; b <= 30; b++) {
                final int x = a, y = b;
                Harness.show(() -> new Solution().generateIntegers(x, y), x, y);
            }
        }
    }
}
