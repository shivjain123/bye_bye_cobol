       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-RESP   PIC 9(4).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE DFHRESP(NOTFND) TO WS-RESP.
           DISPLAY "RESP=[" WS-RESP "]".
           IF WS-RESP = DFHRESP(NOTFND)
               DISPLAY "IS NOTFND"
           END-IF.
           IF WS-RESP = DFHRESP(NORMAL) OR DFHRESP(DUPREC)
               DISPLAY "WRONG"
           ELSE
               DISPLAY "NOT NORMAL OR DUPREC"
           END-IF.
           EVALUATE WS-RESP
               WHEN DFHRESP(NORMAL)
                   DISPLAY "EVAL NORMAL"
               WHEN DFHRESP(NOTFND)
                   DISPLAY "EVAL NOTFND"
               WHEN OTHER
                   DISPLAY "EVAL OTHER"
           END-EVALUATE.
           MOVE DFHPF3 TO EIBAID.
           IF EIBAID = DFHPF3
               DISPLAY "PF3"
           END-IF.
           IF EIBAID = DFHENTER
               DISPLAY "WRONG2"
           ELSE
               DISPLAY "NOT ENTER"
           END-IF.
           IF EIBCALEN = 0
               DISPLAY "CALEN 0"
           END-IF.
           STOP RUN.