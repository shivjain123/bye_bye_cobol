       IDENTIFICATION DIVISION.
       PROGRAM-ID. NUMCHK.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT IO-FILE ASSIGN TO 'numchk.txt'
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD IO-FILE.
       01 IO-REC PIC X(5).
       WORKING-STORAGE SECTION.
       01 WS-EOF PIC X VALUE 'N'.
       01 WS-IN.
          05 WS-NUM PIC 9(5).
       01 WS-SGN PIC S9(3).
       01 WS-SGNX REDEFINES WS-SGN PIC X(3).
       01 WS-P PIC S9(3) COMP-3.
       01 WS-PX REDEFINES WS-P PIC X(2).
       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN OUTPUT IO-FILE
           MOVE '00042' TO IO-REC
           WRITE IO-REC
           MOVE 'ABCDE' TO IO-REC
           WRITE IO-REC
           MOVE '12 45' TO IO-REC
           WRITE IO-REC
           CLOSE IO-FILE
           OPEN INPUT IO-FILE
           PERFORM UNTIL WS-EOF = 'Y'
               READ IO-FILE INTO WS-IN
                   AT END
                       MOVE 'Y' TO WS-EOF
                   NOT AT END
                       IF WS-NUM IS NUMERIC
                           DISPLAY IO-REC ' NUMERIC'
                       ELSE
                           DISPLAY IO-REC ' NOT NUMERIC'
                       END-IF
               END-READ
           END-PERFORM
           CLOSE IO-FILE
           MOVE -5 TO WS-SGN
           IF WS-SGN IS NUMERIC
               DISPLAY 'SIGNED OK'
           ELSE
               DISPLAY 'SIGNED BAD'
           END-IF
           MOVE '0Z5' TO WS-SGNX
           IF WS-SGN IS NUMERIC
               DISPLAY 'SIGNED OK'
           ELSE
               DISPLAY 'SIGNED BAD'
           END-IF
           MOVE 123 TO WS-P
           IF WS-P IS NUMERIC
               DISPLAY 'PACKED OK'
           ELSE
               DISPLAY 'PACKED BAD'
           END-IF
           MOVE 'ZZ' TO WS-PX
           IF WS-P IS NUMERIC
               DISPLAY 'PACKED OK'
           ELSE
               DISPLAY 'PACKED BAD'
           END-IF
           STOP RUN.
