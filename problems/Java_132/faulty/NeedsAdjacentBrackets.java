/** Bug: looks for "[[" and "]]" as neighbours, so "[[][]" is missed. */
class Solution {
    public boolean isNested(String string) {
        int open = string.indexOf("[[");
        int close = string.lastIndexOf("]]");
        return open >= 0 && open < close;
    }
}
