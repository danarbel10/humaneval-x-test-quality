/** Every string of '[' and ']' with length 0 to 10. */
class Probe {
    public static void main(String[] args) {
        for (int length = 0; length <= 10; length++) {
            for (int bits = 0; bits < (1 << length); bits++) {
                StringBuilder text = new StringBuilder();
                for (int i = 0; i < length; i++) {
                    text.append((bits >> i & 1) == 0 ? '[' : ']');
                }
                String input = text.toString();
                Harness.show(() -> new Solution().isNested(input), input);
            }
        }
    }
}
