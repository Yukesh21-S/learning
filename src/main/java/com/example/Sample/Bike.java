package com.example.Sample;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Scope;
import org.springframework.stereotype.Component;

@Component
@Scope("prototype")

public class Bike {
	
//	@Autowired
//	@Qualifier("stream")
//	Engine e;
//	
//	
//	public void whichengine()
//	{
//		e.enginename();
//	}
	
	Bike()
	{
		System.out.println("Bike hello");
	}
	
}
