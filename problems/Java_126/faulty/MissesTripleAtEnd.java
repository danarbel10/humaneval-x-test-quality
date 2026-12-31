import java.util.*;

/** Bug: the loop stops one step too early, so a triple at the end is missed. */
class Solution {
    public boolean isSorted(List<Integer> lst) {
        for (int i = 1; i < lst.size(); i++) {
            if (lst.get(i) < lst.get(i - 1)) {
                return false;
            }
        }
        for (int i = 0; i < lst.size() - 3; i++) {
            if (lst.get(i).equals(lst.get(i + 1)) && lst.get(i).equals(lst.get(i + 2))) {
                return false;
            }
        }
        return true;
    }
}
