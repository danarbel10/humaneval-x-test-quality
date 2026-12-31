/** Written from the prompt only: a nested pair means that "[[]]" is a subsequence. */
class Solution {
    public boolean isNested(String string) {
        String wanted = "[[]]";
        int found = 0;
        for (char c : string.toCharArray()) {
            if (found < 4 && c == wanted.charAt(found)) {
                found++;
            }
        }
        return found == 4;
    }
}
