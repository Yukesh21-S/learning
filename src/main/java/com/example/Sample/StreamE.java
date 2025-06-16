package com.example.Sample;

import org.springframework.stereotype.Component;

@Component("stream")
public class StreamE implements Engine{

	@Override
	public void enginename() {
		// TODO Auto-generated method stub
		
		System.out.print("Stream engine");
	}

}
