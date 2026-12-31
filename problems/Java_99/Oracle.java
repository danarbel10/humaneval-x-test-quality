import java.math.*;

/** Written from the prompt only. BigDecimal HALF_UP rounds ties away from zero. */
class Solution {
    public int countUpper(String value) {
        return new BigDecimal(value).setScale(0, RoundingMode.HALF_UP).intValueExact();
    }
}
